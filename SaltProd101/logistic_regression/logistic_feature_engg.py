"""
Complete Salt Production Feature Engineering - All 6 Regions
=============================================================
UPDATED VERSION with configurable file paths
"""

import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# ==============================================================================
# CONFIGURATION - UPDATE THESE PATHS FOR YOUR LOCAL MACHINE
# ==============================================================================

# Base directory where your CSV files are located
BASE_DIR = r"C:\Users\Utsav.Khairnar\proj\Salt Prod 101\logistic_regression\region wise weather csv"

# Weather data files
WEATHER_FILES = {
    'kutch': f"{BASE_DIR}\\kutch_csv.csv",
    'jamnagar': f"{BASE_DIR}\\jamnagar_csv.csv",
    'little_rann': f"{BASE_DIR}\\little_rann_csv.csv",
    'maliya': f"{BASE_DIR}\\maliya_csv.csv",
    'saurashtra': f"{BASE_DIR}\\saurashtra_csv.csv",
    'south_gujarat': f"{BASE_DIR}\\south_gujarat_csv.csv"
}

# Production data file (update this path too)
PRODUCTION_FILE = f"{BASE_DIR}\\guj_prod_csv.csv"

# Output directory (where results will be saved)
OUTPUT_DIR = f"{BASE_DIR}\\output"

# ==============================================================================

# Seasonal production weights based on PDF analysis (slide 24 and production charts)
SEASONAL_WEIGHTS = {
    'production_season': {
        'months': [10, 11, 12, 1, 2, 3, 4, 5],  # Oct-May
        'total_weight': 0.92,  # 92% of annual production
        'monthly_distribution': {
            # Based on evaporation rates from PDF
            10: 0.11,  # October - high evaporation
            11: 0.10,  # November
            12: 0.08,  # December - low evaporation
            1:  0.09,  # January - low evaporation
            2:  0.09,  # February - low evaporation
            3:  0.12,  # March - ramping up
            4:  0.15,  # April - highest evaporation
            5:  0.18,  # May - peak production
        }
    },
    'monsoon_season': {
        'months': [6, 7, 8, 9],  # Jun-Sep
        'total_weight': 0.08,  # 8% of annual production
        'monthly_distribution': {
            6: 0.03,
            7: 0.02,
            8: 0.02,
            9: 0.01,
        }
    }
}

def load_all_weather_data():
    """Load weather data for all 6 regions"""
    print("="*80)
    print("LOADING WEATHER DATA FOR ALL REGIONS")
    print("="*80)
    
    all_weather = {}
    
    for region, filepath in WEATHER_FILES.items():
        print(f"\nReading {region} from: {filepath}")
        
        try:
            # Kutch has metadata rows, others don't
            if region == 'kutch':
                df = pd.read_csv(filepath, skiprows=3, encoding='utf-8')
            else:
                df = pd.read_csv(filepath, encoding='utf-8')
            
            # Standardize column names
            date_col = df.columns[0]
            df = df.rename(columns={date_col: 'date'})
            
            # Clean other column names
            df.columns = [
                'date',
                'wind_speed_max',
                'humidity_mean',
                'precipitation_sum',
                'temp_max',
                'temp_mean',
                'temp_min',
                'wind_direction'
            ]
            
            # Convert date
            df['date'] = pd.to_datetime(df['date'], format='%d-%m-%Y')
            
            # Filter to valid date range (2015-2024)
            df = df[(df['date'] >= '2015-01-01') & (df['date'] <= '2024-12-31')]
            
            # Add region identifier
            df['region'] = region
            
            # Sort by date
            df = df.sort_values('date').reset_index(drop=True)
            
            all_weather[region] = df
            
            print(f"  ✓ Loaded {len(df)} days ({df['date'].min().date()} to {df['date'].max().date()})")
            
        except FileNotFoundError:
            print(f"  ✗ ERROR: File not found!")
            print(f"    Please check if file exists at: {filepath}")
            continue
        except Exception as e:
            print(f"  ✗ ERROR: {str(e)}")
            continue
    
    if len(all_weather) == 0:
        raise Exception("No weather data loaded! Please check file paths.")
    
    print(f"\n✓ Successfully loaded {len(all_weather)} regions")
    
    return all_weather

def load_production_data():
    """Load and restructure production data"""
    print("\n" + "="*80)
    print("LOADING PRODUCTION DATA")
    print("="*80)
    print(f"Reading from: {PRODUCTION_FILE}")
    
    try:
        df = pd.read_csv(PRODUCTION_FILE, skiprows=3, encoding='utf-8')
    except FileNotFoundError:
        print(f"✗ ERROR: Production file not found!")
        print(f"  Please check if file exists at: {PRODUCTION_FILE}")
        raise
    
    # Map region names to match weather data keys
    region_mapping = {
        'kutch': 'kutch',
        'maliya': 'maliya',
        'jamnagar': 'jamnagar',
        'saurashtra': 'saurashtra',
        'south_gujarat': 'south_gujarat',
        'little_rann': 'little_rann'
    }
    
    # Years from 2024 back to 2009
    years = list(range(2024, 2008, -1))
    
    production_data = []
    
    for idx in range(6):  # 6 regions
        region_raw = df.iloc[idx, 1]  # Region name column
        
        # Get production values (every 2nd column starting from column 3)
        prod_values = []
        for col_idx in range(3, len(df.columns), 2):
            val = df.iloc[idx, col_idx]
            if pd.notna(val):
                prod_values.append(float(val))
        
        # Create records
        for year, prod in zip(years, prod_values):
            production_data.append({
                'region': region_raw,
                'year': year,
                'production_lac_mt': prod
            })
    
    prod_df = pd.DataFrame(production_data)
    
    # Map region names
    prod_df['region'] = prod_df['region'].map(region_mapping)
    
    # Filter to years with weather data (2015-2024)
    prod_df = prod_df[(prod_df['year'] >= 2015) & (prod_df['year'] <= 2024)]
    
    print(f"✓ Loaded production data for {len(prod_df['region'].unique())} regions")
    print(f"  Years: {prod_df['year'].min()} to {prod_df['year'].max()}")
    
    return prod_df

def disaggregate_production_to_weekly(production_df):
    """
    Disaggregate yearly production into weekly estimates
    based on seasonal patterns from PDF
    """
    print("\n" + "="*80)
    print("DISAGGREGATING PRODUCTION TO WEEKLY ESTIMATES")
    print("="*80)
    
    weekly_production = []
    
    for _, row in production_df.iterrows():
        region = row['region']
        year = row['year']
        annual_prod = row['production_lac_mt']
        
        # Generate all weeks for this year
        start_date = pd.Timestamp(f'{year}-01-01')
        end_date = pd.Timestamp(f'{year}-12-31')
        
        # Create weekly periods
        weeks = pd.date_range(start=start_date, end=end_date, freq='W-MON')
        
        for week_start in weeks:
            week_end = week_start + pd.Timedelta(days=6)
            week_num = week_start.isocalendar()[1]
            month = week_start.month
            
            # Determine season and get weight
            if month in SEASONAL_WEIGHTS['production_season']['months']:
                season = 'production_season'
                monthly_weight = SEASONAL_WEIGHTS['production_season']['monthly_distribution'].get(month, 0.10)
            else:
                season = 'monsoon_season'
                monthly_weight = SEASONAL_WEIGHTS['monsoon_season']['monthly_distribution'].get(month, 0.02)
            
            # Calculate weekly production estimate
            # Assume ~4.33 weeks per month
            weekly_prod_estimate = annual_prod * monthly_weight / 4.33
            
            weekly_production.append({
                'region': region,
                'year': year,
                'week': week_num,
                'week_start_date': week_start,
                'week_end_date': week_end,
                'month': month,
                'season': season,
                'annual_production': annual_prod,
                'weekly_production_estimate': weekly_prod_estimate,
                'monthly_weight': monthly_weight
            })
    
    weekly_prod_df = pd.DataFrame(weekly_production)
    
    print(f"✓ Created {len(weekly_prod_df)} weekly production estimates")
    
    return weekly_prod_df

def create_weekly_weather_features(weather_df):
    """Create weekly aggregated weather features"""
    print("\n" + "="*80)
    print("CREATING WEEKLY WEATHER FEATURES")
    print("="*80)
    
    df = weather_df.copy()
    df['year'] = df['date'].dt.year
    df['week'] = df['date'].dt.isocalendar().week
    df['month'] = df['date'].dt.month
    
    # Group by region, year, and week
    weekly = df.groupby(['region', 'year', 'week']).agg({
        'date': ['min', 'max'],
        'temp_max': ['mean', 'max', 'std'],
        'temp_mean': ['mean'],
        'temp_min': ['mean', 'min'],
        'humidity_mean': ['mean', 'max', 'std'],
        'precipitation_sum': ['sum', 'max'],
        'wind_speed_max': ['mean', 'max'],
        'month': 'first'
    }).reset_index()
    
    # Flatten columns
    weekly.columns = ['_'.join(col).strip('_') if col[1] else col[0] 
                      for col in weekly.columns.values]
    
    # Rename for clarity
    weekly = weekly.rename(columns={
        'date_min': 'week_start_date',
        'date_max': 'week_end_date',
        'temp_max_mean': 'weekly_avg_temp_max',
        'temp_max_max': 'weekly_max_temp',
        'temp_max_std': 'weekly_temp_max_std',
        'temp_mean_mean': 'weekly_avg_temp_mean',
        'temp_min_mean': 'weekly_avg_temp_min',
        'temp_min_min': 'weekly_min_temp',
        'humidity_mean_mean': 'weekly_avg_humidity',
        'humidity_mean_max': 'weekly_max_humidity',
        'humidity_mean_std': 'weekly_humidity_std',
        'precipitation_sum_sum': 'weekly_total_rainfall',
        'precipitation_sum_max': 'weekly_max_daily_rainfall',
        'wind_speed_max_mean': 'weekly_avg_wind_speed',
        'wind_speed_max_max': 'weekly_max_wind_speed',
        'month_first': 'month'
    })
    
    # Add threshold-based counts
    daily_counts = df.groupby(['region', 'year', 'week']).apply(
        lambda x: pd.Series({
            'days_above_35C': (x['temp_max'] > 35).sum(),
            'days_above_40C': (x['temp_max'] > 40).sum(),
            'days_below_20C': (x['temp_min'] < 20).sum(),
            'days_above_60_humidity': (x['humidity_mean'] > 60).sum(),
            'days_below_50_humidity': (x['humidity_mean'] < 50).sum(),
            'days_with_rain': (x['precipitation_sum'] > 0).sum(),
            'days_with_heavy_rain': (x['precipitation_sum'] > 10).sum(),
        })
    ).reset_index()
    
    # Merge
    weekly = weekly.merge(daily_counts, on=['region', 'year', 'week'])
    
    print(f"✓ Created {len(weekly)} weekly weather records")
    
    return weekly

def create_composite_features(weekly_df):
    """Create composite weather features"""
    
    df = weekly_df.copy()
    
    # Temperature range
    df['weekly_temp_range'] = df['weekly_max_temp'] - df['weekly_min_temp']
    
    # Evaporation potential score
    temp_score = np.clip((df['weekly_avg_temp_max'] - 20) / 20, 0, 1)
    humidity_score = np.clip((80 - df['weekly_avg_humidity']) / 40, 0, 1)
    rain_score = np.clip(1 - (df['weekly_total_rainfall'] / 50), 0, 1)
    
    df['evaporation_potential_score'] = (temp_score + humidity_score + rain_score) / 3
    
    # Production favorability index
    df['production_favorability_index'] = (
        0.35 * temp_score + 
        0.35 * humidity_score + 
        0.20 * rain_score +
        0.10 * (df['days_above_35C'] / 7)
    )
    
    # Binary indicators
    df['is_good_production_week'] = (
        (df['weekly_avg_temp_max'] > 30) &
        (df['weekly_avg_humidity'] < 60) &
        (df['weekly_total_rainfall'] < 10)
    ).astype(int)
    
    df['is_rainy_week'] = (df['weekly_total_rainfall'] > 20).astype(int)
    
    # Weather stability
    df['weather_stability_score'] = 1 / (1 + df['weekly_temp_max_std'].fillna(1))
    
    # Season indicators
    df['is_production_season'] = df['month'].isin([10, 11, 12, 1, 2, 3, 4, 5]).astype(int)
    df['is_monsoon_season'] = df['month'].isin([6, 7, 8, 9]).astype(int)
    
    return df

def merge_weather_and_production(weekly_weather, weekly_production):
    """Merge weekly weather features with weekly production estimates"""
    print("\n" + "="*80)
    print("MERGING WEATHER AND PRODUCTION DATA")
    print("="*80)
    
    # Merge on region, year, and week
    final_df = weekly_weather.merge(
        weekly_production[['region', 'year', 'week', 'season', 'annual_production', 
                           'weekly_production_estimate', 'monthly_weight']],
        on=['region', 'year', 'week'],
        how='inner'
    )
    
    print(f"✓ Merged dataset shape: {final_df.shape}")
    
    # Create target variable: Above/below average weekly production
    avg_weekly_prod = final_df.groupby(['region', 'season'])['weekly_production_estimate'].transform('mean')
    
    final_df['weekly_production_above_average'] = (
        final_df['weekly_production_estimate'] > avg_weekly_prod
    ).astype(int)
    
    print(f"  Target distribution: {final_df['weekly_production_above_average'].value_counts().to_dict()}")
    
    return final_df

def main():
    """Main execution"""
    import os
    
    print("\n" + "="*80)
    print("SALT PRODUCTION FEATURE ENGINEERING")
    print("All 6 Regions with Proper Production Disaggregation")
    print("="*80)
    
    # Create output directory if it doesn't exist
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        print(f"Created output directory: {OUTPUT_DIR}")
    
    try:
        # Step 1: Load all weather data
        all_weather = load_all_weather_data()
        weather_combined = pd.concat(all_weather.values(), ignore_index=True)
        
        # Step 2: Load production data
        production_df = load_production_data()
        
        # Step 3: Disaggregate production to weekly estimates
        weekly_production = disaggregate_production_to_weekly(production_df)
        
        # Step 4: Create weekly weather features
        weekly_weather = create_weekly_weather_features(weather_combined)
        
        # Step 5: Add composite features
        print("\n" + "="*80)
        print("ADDING COMPOSITE FEATURES")
        print("="*80)
        weekly_weather = create_composite_features(weekly_weather)
        print(f"✓ Total features: {len(weekly_weather.columns)}")
        
        # Step 6: Merge weather and production
        final_dataset = merge_weather_and_production(weekly_weather, weekly_production)
        
        # Step 7: Save
        output_file = os.path.join(OUTPUT_DIR, 'salt_production_all_regions_weekly.csv')
        final_dataset.to_csv(output_file, index=False)
        print(f"\n✓ Dataset saved to: {output_file}")
        
        # Summary
        print("\n" + "="*80)
        print("SUMMARY")
        print("="*80)
        print(f"Total records: {len(final_dataset)}")
        print(f"Regions: {final_dataset['region'].nunique()}")
        print(f"Years: {final_dataset['year'].min()} - {final_dataset['year'].max()}")
        print(f"Features: {len(final_dataset.columns)}")
        
        print("\n" + "="*80)
        print("COMPLETE!")
        print("="*80)
        
        return final_dataset
        
    except Exception as e:
        print(f"\n✗ ERROR: {str(e)}")
        print("\nPlease check:")
        print("1. File paths in the CONFIGURATION section at the top of this script")
        print("2. All CSV files exist in the specified directory")
        print("3. Files are not open in Excel or another program")
        raise

if __name__ == "__main__":
    df = main()