import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, roc_curve
from sklearn.model_selection import train_test_split
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# STEP 1: LOAD DATA
# ============================================================================

print("Loading data...")
daily_df = pd.read_csv('daily_weather_prod_direction_all_regions.csv')
daily_df['Date'] = pd.to_datetime(daily_df['Date'])
daily_df['region'] = daily_df['Region'].str.lower()

print(f"Daily data: {len(daily_df)} records")
print(f"Regions: {daily_df['region'].unique()}")

# ============================================================================
# STEP 2: DEFINE YEARLY PRODUCTION DATA
# ============================================================================
# TODO: Replace these with actual values you have
yearly_production = {
    'jamnagar': 39.5,      # in lakhs MT (3.95M MT)
    'kutch': 150.0,
    'little_rann': 45.0,
    'maliya': 28.0,
    'saurashtra': 35.0,
    'south_gujarat': 22.0
}

# ============================================================================
# STEP 3: MONTHLY DISTRIBUTION FACTORS (from your PPT)
# ============================================================================
# Based on: Oct-Nov (15-25%), Jan-Mar (40-50%), Apr-Jun (25-35%)
# This distributes production across the season

monthly_distribution = {
    'January': 0.12,     # 12% of annual
    'February': 0.15,    # 15% (peak)
    'March': 0.16,       # 16% (peak)
    'April': 0.12,       # 12% (still good)
    'May': 0.10,         # 10% (declining)
    'June': 0.08,        # 8% (end of season, rains start)
    'October': 0.08,     # 8% (season starts)
    'November': 0.12,    # 12% (ramps up)
    'December': 0.07,    # 7% (buffer, still rains possible)
    # Rest of year (Jul-Sep): 0% (monsoon, no production)
}

print("\nMonthly Distribution Factors:")
print(f"Sum: {sum(monthly_distribution.values()):.2f}")  # Should be close to 1.0
print(monthly_distribution)

# ============================================================================
# STEP 4: ASSIGN WEEKLY PRODUCTION TO AGGREGATED DATA
# ============================================================================

def assign_weekly_production(daily_data, yearly_prod_dict, monthly_dist_dict):
    """
    For each week, calculate production based on:
    - Which months the week falls in
    - Yearly production for that region
    - Monthly distribution weights
    """
    
    weekly_data = []
    daily_data['iso_year'] = daily_data['Date'].dt.isocalendar().year
    daily_data['iso_week'] = daily_data['Date'].dt.isocalendar().week
    daily_data['month'] = daily_data['Date'].dt.strftime('%B')
    
    for (region, iso_year, iso_week), group in daily_data.groupby(
        ['region', 'iso_year', 'iso_week']
    ):
        if len(group) >= 5:
            # Get monthly distribution for this week
            # (most weeks will be entirely in one month)
            months_in_week = group['month'].unique()
            
            # Calculate weighted distribution for this week
            weekly_dist_weight = 0
            for month in months_in_week:
                if month in monthly_dist_dict:
                    # Proportion of days in this week from this month
                    days_in_month = len(group[group['month'] == month])
                    total_days = len(group)
                    weight = (days_in_month / total_days) * monthly_dist_dict[month]
                    weekly_dist_weight += weight
            
            # Calculate weekly production
            annual_prod = yearly_prod_dict.get(region, 0)
            # Assume 52 weeks in production season
            # So weekly_prod = (annual_prod * monthly_weight) / (weeks_in_season / 52)
            weekly_prod = annual_prod * weekly_dist_weight
            
            # Aggregate weather features
            agg_dict = {
                'region': region,
                'year': iso_year,
                'week': iso_week,
                'week_start_date': group['Date'].min(),
                'week_end_date': group['Date'].max(),
                'num_days': len(group),
                # Temperature
                'temp_max_mean': group['Temp_Max'].mean(),
                'temp_max_std': group['Temp_Max'].std(),
                'temp_mean_mean': group['Temp_Mean'].mean(),
                'temp_mean_std': group['Temp_Mean'].std(),
                'temp_min_mean': group['Temp_Min'].mean(),
                'temp_min_std': group['Temp_Min'].std(),
                # Humidity
                'humidity_mean': group['Humidity'].mean(),
                'humidity_std': group['Humidity'].std(),
                'humidity_max': group['Humidity'].max(),
                # Wind
                'wind_max_mean': group['Wind_Max'].mean(),
                'wind_max_std': group['Wind_Max'].std(),
                'wind_max_max': group['Wind_Max'].max(),
                # Rain
                'rain_total': group['Rain'].sum(),
                'rain_mean': group['Rain'].mean(),
                'rain_days': (group['Rain'] > 0).sum(),
                # PRODUCTION TARGET (weekly)
                'weekly_production': weekly_prod,
            }
            
            weekly_data.append(agg_dict)
    
    return pd.DataFrame(weekly_data)

# Create weekly data with production
weekly_features = assign_weekly_production(daily_df, yearly_production, monthly_distribution)

print(f"\nWeekly aggregated data: {len(weekly_features)} weeks")
print(f"\nProduction statistics by region:")
print(weekly_features.groupby('region')['weekly_production'].agg(['count', 'sum', 'mean', 'min', 'max']))

# ============================================================================
# STEP 5: CREATE TARGET VARIABLE (Production Increase/Decrease)
# ============================================================================

# Sort by region and week
weekly_features = weekly_features.sort_values(['region', 'year', 'week']).reset_index(drop=True)

# Calculate week-to-week change
weekly_features['prod_increase'] = 0  # Default

for region in weekly_features['region'].unique():
    region_mask = weekly_features['region'] == region
    region_data = weekly_features[region_mask]
    
    # Calculate differences
    prod_diff = region_data['weekly_production'].diff()
    
    # Update the target (0 = decrease, 1 = increase)
    increase_mask = prod_diff > 0
    weekly_features.loc[region_mask, 'prod_increase'] = (increase_mask).astype(int)

# Remove first row of each region (NaN target)
weekly_features = weekly_features.dropna(subset=['prod_increase'])
weekly_features['prod_increase'] = weekly_features['prod_increase'].astype(int)

print(f"\nTarget distribution:")
print(weekly_features['prod_increase'].value_counts())
print(f"Class balance: {weekly_features['prod_increase'].mean():.2%} increase")

# ============================================================================
# STEP 6: PREPARE FEATURES & TRAIN MODEL
# ============================================================================

feature_cols = ['temp_max_mean', 'temp_max_std', 'temp_mean_mean', 'temp_mean_std',
                'temp_min_mean', 'temp_min_std', 'humidity_mean', 'humidity_std',
                'humidity_max', 'wind_max_mean', 'wind_max_std', 'wind_max_max',
                'rain_total', 'rain_mean', 'rain_days']

X = weekly_features[feature_cols].fillna(0)
y = weekly_features['prod_increase']

print(f"\nDataset: X={X.shape}, y={y.shape}")

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Standardize
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Train model
print("\nTraining Logistic Regression...")
model = LogisticRegression(
    max_iter=1000,
    random_state=42,
    class_weight='balanced',
    solver='lbfgs'
)

model.fit(X_train_scaled, y_train)

# Evaluate
y_train_pred = model.predict(X_train_scaled)
y_test_pred = model.predict(X_test_scaled)
y_test_proba = model.predict_proba(X_test_scaled)[:, 1]

train_score = model.score(X_train_scaled, y_train)
test_score = model.score(X_test_scaled, y_test)
roc_auc = roc_auc_score(y_test, y_test_proba)

print(f"\n{'='*60}")
print(f"MODEL PERFORMANCE")
print(f"{'='*60}")
print(f"Training Accuracy: {train_score:.4f}")
print(f"Test Accuracy: {test_score:.4f}")
print(f"ROC-AUC Score: {roc_auc:.4f}")

print(f"\nClassification Report:")
print(classification_report(y_test, y_test_pred, target_names=['Decrease', 'Increase']))

print(f"\nConfusion Matrix:")
print(confusion_matrix(y_test, y_test_pred))

# Feature importance
feature_importance = pd.DataFrame({
    'feature': feature_cols,
    'coefficient': model.coef_[0]
}).sort_values('coefficient', key=abs, ascending=False)

print(f"\n{'='*60}")
print(f"TOP 10 FEATURES")
print(f"{'='*60}")
print(feature_importance.head(10).to_string(index=False))

# ============================================================================
# STEP 7: SAVE MODEL
# ============================================================================

print("\nSaving model files...")
joblib.dump(model, 'logistic_model.pkl')
joblib.dump(scaler, 'scaler.pkl')
joblib.dump(feature_cols, 'feature_cols.pkl')
joblib.dump(yearly_production, 'yearly_production.pkl')
joblib.dump(monthly_distribution, 'monthly_distribution.pkl')

# ============================================================================
# STEP 8: VISUALIZATIONS
# ============================================================================

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Feature importance
ax = axes[0, 0]
top_features = feature_importance.head(15)
colors = ['green' if x > 0 else 'red' for x in top_features['coefficient']]
ax.barh(range(len(top_features)), top_features['coefficient'], color=colors)
ax.set_yticks(range(len(top_features)))
ax.set_yticklabels(top_features['feature'], fontsize=9)
ax.set_xlabel('Coefficient')
ax.set_title('Top 15 Feature Importance')
ax.axvline(x=0, color='black', linestyle='-', linewidth=0.5)
ax.invert_yaxis()

# Confusion matrix
ax = axes[0, 1]
cm = confusion_matrix(y_test, y_test_pred)
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax,
            xticklabels=['Decrease', 'Increase'],
            yticklabels=['Decrease', 'Increase'])
ax.set_ylabel('True')
ax.set_xlabel('Predicted')
ax.set_title(f'Confusion Matrix (Acc: {test_score:.4f})')

# ROC curve
ax = axes[1, 0]
fpr, tpr, _ = roc_curve(y_test, y_test_proba)
ax.plot(fpr, tpr, label=f'ROC (AUC={roc_auc:.4f})', linewidth=2)
ax.plot([0, 1], [0, 1], 'k--', label='Random')
ax.set_xlabel('False Positive Rate')
ax.set_ylabel('True Positive Rate')
ax.set_title('ROC Curve')
ax.legend()
ax.grid(True, alpha=0.3)

# Probability distribution
ax = axes[1, 1]
ax.hist(y_test_proba[y_test == 0], bins=20, alpha=0.6, label='Actual Decrease', edgecolor='black')
ax.hist(y_test_proba[y_test == 1], bins=20, alpha=0.6, label='Actual Increase', edgecolor='black')
ax.set_xlabel('Predicted Probability of Increase')
ax.set_ylabel('Count')
ax.set_title('Prediction Distribution')
ax.legend()

plt.tight_layout()
plt.savefig('model_evaluation.png', dpi=300, bbox_inches='tight')
print("✓ Saved model_evaluation.png")

# Save predictions
pd.DataFrame({
    'actual': y_test.values,
    'predicted': y_test_pred,
    'prob_increase': y_test_proba,
}).to_csv('test_predictions.csv', index=False)

# Save weekly features with production for reference
weekly_features.to_csv('weekly_features_with_production.csv', index=False)

print("\n" + "="*60)
print("SUCCESS!")
print("="*60)
print("Files created:")
print("  ✓ logistic_model.pkl")
print("  ✓ scaler.pkl")
print("  ✓ feature_cols.pkl")
print("  ✓ yearly_production.pkl")
print("  ✓ monthly_distribution.pkl")
print("  ✓ model_evaluation.png")
print("  ✓ test_predictions.csv")
print("  ✓ weekly_features_with_production.csv")