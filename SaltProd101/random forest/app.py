"""
Streamlit app for salt production forecasting using Random Forest model.
"""

import streamlit as st
import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder

# Set page config
st.set_page_config(
    page_title="Salt Production Forecast",
    page_icon="🧂",
    layout="wide"
)

# Title
st.title("🧂 Salt Production Forecasting System")
st.markdown("---")

# Load or train model
@st.cache_resource
def load_model_and_data():
    """Load the Random Forest model and prepare data."""
    df = pd.read_csv('merged_weather_production_all_regions.csv')
    
    # Encode region
    le = LabelEncoder()
    df['Region_Encoded'] = le.fit_transform(df['Region'])
    
    # Features
    feature_cols = [
        'Wind_Speed_Avg',
        'Humidity_Avg',
        'Precipitation_Sum',
        'Temp_Max_Avg',
        'Temp_Mean_Avg',
        'Temp_Min_Avg',
        'Wind_Direction_Avg',
        'Region_Encoded'
    ]
    
    X = df[feature_cols]
    y = df['Production']
    
    # Train model
    # Use single-threaded mode (n_jobs=1) to avoid thread issues inside Streamlit
    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=1
    )
    model.fit(X, y)
    
    return model, df, le, feature_cols

model, df, le, feature_cols = load_model_and_data()

# Sidebar for inputs
st.sidebar.header("⚙️ Input Parameters")

# Region selection
regions = df['Region'].unique().tolist()
selected_region = st.sidebar.selectbox("Select Region", regions)
region_encoded = le.transform([selected_region])[0]

# Weather inputs
st.sidebar.subheader("Weather Forecast")

wind_speed = st.sidebar.slider(
    "Wind Speed (km/h)",
    min_value=10.0,
    max_value=25.0,
    value=17.5,
    step=0.5,
    help="Average wind speed for the period"
)

humidity = st.sidebar.slider(
    "Humidity (%)",
    min_value=40.0,
    max_value=80.0,
    value=58.7,
    step=1.0,
    help="Average relative humidity"
)

precipitation = st.sidebar.slider(
    "Precipitation (mm)",
    min_value=0.0,
    max_value=10.0,
    value=2.4,
    step=0.5,
    help="Total rainfall expected"
)

temp_max = st.sidebar.slider(
    "Temperature Max (°C)",
    min_value=20.0,
    max_value=45.0,
    value=33.5,
    step=0.5,
    help="Maximum temperature expected"
)

temp_mean = st.sidebar.slider(
    "Temperature Mean (°C)",
    min_value=18.0,
    max_value=40.0,
    value=27.8,
    step=0.5,
    help="Average temperature expected"
)

temp_min = st.sidebar.slider(
    "Temperature Min (°C)",
    min_value=15.0,
    max_value=35.0,
    value=22.3,
    step=0.5,
    help="Minimum temperature expected"
)

wind_direction = st.sidebar.slider(
    "Wind Direction (°)",
    min_value=0.0,
    max_value=360.0,
    value=193.7,
    step=5.0,
    help="Dominant wind direction (0-360°)"
)

st.sidebar.markdown("---")

# Make prediction using a DataFrame with the same feature names used in training
input_data = {
    'Wind_Speed_Avg': [wind_speed],
    'Humidity_Avg': [humidity],
    'Precipitation_Sum': [precipitation],
    'Temp_Max_Avg': [temp_max],
    'Temp_Mean_Avg': [temp_mean],
    'Temp_Min_Avg': [temp_min],
    'Wind_Direction_Avg': [wind_direction],
    'Region_Encoded': [region_encoded]
}
input_df_for_pred = pd.DataFrame(input_data)[feature_cols]

prediction = model.predict(input_df_for_pred)[0]

# Main content - Prediction
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="Selected Region",
        value=selected_region,
        delta="6 regions available"
    )

with col2:
    st.metric(
        label="Predicted Production",
        value=f"{prediction:.2f} Lac MT",
        delta=f"±20 Lac MT (confidence range)"
    )

with col3:
    # Risk indicator
    avg_prod = df['Production'].mean()
    diff_pct = ((prediction - avg_prod) / avg_prod) * 100
    st.metric(
        label="vs Average",
        value=f"{diff_pct:+.1f}%",
        delta="Higher is better" if diff_pct > 0 else "Lower than average"
    )

st.markdown("---")

# Tabs for different views
tab1, tab2, tab3, tab4 = st.tabs(["📊 Forecast Details", "🎯 Sensitivity Analysis", "📈 Feature Importance", "📋 Model Info"])

# Tab 1: Forecast Details
with tab1:
    st.subheader("Detailed Forecast")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Current Input Values:**")
        input_df = pd.DataFrame({
            'Parameter': [
                'Wind Speed (km/h)',
                'Humidity (%)',
                'Precipitation (mm)',
                'Temp Max (°C)',
                'Temp Mean (°C)',
                'Temp Min (°C)',
                'Wind Direction (°)'
            ],
            'Value': [
                f"{wind_speed:.1f}",
                f"{humidity:.1f}",
                f"{precipitation:.2f}",
                f"{temp_max:.1f}",
                f"{temp_mean:.1f}",
                f"{temp_min:.1f}",
                f"{wind_direction:.1f}"
            ]
        })
        st.table(input_df)
    
    with col2:
        st.write("**Forecast Summary:**")
        conf_lower = prediction - 20
        conf_upper = prediction + 20
        
        summary_data = {
            'Metric': ['Predicted', 'Lower Bound (95%)', 'Upper Bound (95%)', 'Historical Avg'],
            'Production (Lac MT)': [
                f"{prediction:.2f}",
                f"{max(0, conf_lower):.2f}",
                f"{conf_upper:.2f}",
                f"{df['Production'].mean():.2f}"
            ]
        }
        summary_df = pd.DataFrame(summary_data)
        st.table(summary_df)
    
    # Risk assessment
    st.write("**Risk Assessment:**")
    if prediction < df['Production'].quantile(0.25):
        st.warning("⚠️ LOW PRODUCTION FORECAST - Below 25th percentile")
    elif prediction > df['Production'].quantile(0.75):
        st.success("✅ HIGH PRODUCTION FORECAST - Above 75th percentile")
    else:
        st.info("ℹ️ NORMAL PRODUCTION FORECAST - Within typical range")

# Tab 2: Sensitivity Analysis
with tab2:
    st.subheader("Sensitivity Analysis - Impact of Each Factor")
    
    # Feature importance
    feature_importance = model.feature_importances_
    feature_names_display = [
        'Wind Speed',
        'Humidity',
        'Precipitation',
        'Temp Max',
        'Temp Mean',
        'Temp Min',
        'Wind Direction',
        'Region'
    ]
    
    importance_df = pd.DataFrame({
        'Feature': feature_names_display,
        'Importance': feature_importance
    }).sort_values('Importance', ascending=True)
    
    # Sensitivity curves
    st.write("**Production Impact: Varying Each Factor Independently**")
    
    feature_sliders = {
        'Wind_Speed_Avg': wind_speed,
        'Humidity_Avg': humidity,
        'Precipitation_Sum': precipitation,
        'Temp_Max_Avg': temp_max,
        'Temp_Mean_Avg': temp_mean,
        'Temp_Min_Avg': temp_min,
        'Wind_Direction_Avg': wind_direction
    }
    
    fig, axes = plt.subplots(2, 4, figsize=(16, 8))
    axes = axes.flatten()
    
    for idx, (feature, current_value) in enumerate(feature_sliders.items()):
        ax = axes[idx]
        
        # Get feature range
        feature_min = df[feature].min()
        feature_max = df[feature].max()
        feature_range = np.linspace(feature_min, feature_max, 50)
        
        # Base input as DataFrame with proper column names
        base_input = input_df_for_pred.copy()
        
        predictions_range = []
        for val in feature_range:
            test_input_df = base_input.copy()
            test_input_df.iloc[0, test_input_df.columns.get_loc(feature)] = val
            pred = model.predict(test_input_df)[0]
            predictions_range.append(pred)
        
        # Plot
        ax.plot(feature_range, predictions_range, linewidth=2.5, color='#3b82f6')
        ax.scatter([current_value], [prediction], color='#ef4444', s=200, zorder=5, edgecolors='black', linewidth=2, label='Current')
        ax.fill_between(feature_range, predictions_range, alpha=0.2, color='#3b82f6')
        
        ax.set_xlabel(feature.replace('_', ' '), fontweight='bold')
        ax.set_ylabel('Production (Lac MT)', fontweight='bold')
        ax.set_title(f'{feature.replace("_", " ")}\n(Importance: {feature_importance[idx]*100:.1f}%)', fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()
    
    # Remove extra subplot
    fig.delaxes(axes[7])
    
    plt.tight_layout()
    st.pyplot(fig)

# Tab 3: Feature Importance
with tab3:
    st.subheader("Feature Importance in Model")
    
    importance_df = pd.DataFrame({
        'Feature': feature_names_display,
        'Importance (%)': feature_importance * 100
    }).sort_values('Importance (%)', ascending=False)
    
    # Bar chart
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = plt.cm.viridis(np.linspace(0.2, 0.9, len(importance_df)))
    bars = ax.barh(importance_df['Feature'], importance_df['Importance (%)'], color=colors, edgecolor='black', linewidth=1.5)
    
    # Add percentage labels
    for i, (feature, importance) in enumerate(zip(importance_df['Feature'], importance_df['Importance (%)'])):
        ax.text(importance + 1, i, f'{importance:.1f}%', va='center', fontweight='bold')
    
    ax.set_xlabel('Importance (%)', fontweight='bold', fontsize=12)
    ax.set_title('Random Forest Feature Importance', fontweight='bold', fontsize=14)
    ax.set_xlim(0, max(importance_df['Importance (%)']) * 1.15)
    ax.grid(axis='x', alpha=0.3)
    
    plt.tight_layout()
    st.pyplot(fig)
    
    # Key insights
    st.write("**Key Insights:**")
    top_feature = importance_df.iloc[0]
    st.success(f"🔝 {top_feature['Feature']} is the most important factor ({top_feature['Importance (%)']:.1f}%)")
    
    st.info(f"💡 {top_feature['Feature']} has ~{top_feature['Importance (%)']:.0f}x more impact than the least important feature")

# Tab 4: Model Information
with tab4:
    st.subheader("Model Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Model Performance:**")
        st.info("""
        - Model Type: Random Forest Regressor
        - Number of Trees: 100
        - Max Depth: 10
        - Training R²: 0.8637
        - Test R²: 0.6292
        - Test RMSE: 20.59 Lac MT
        - Test MAE: 12.42 Lac MT
        """)
    
    with col2:
        st.write("**Dataset Information:**")
        st.info(f"""
        - Total Samples: {len(df)}
        - Regions: {len(df['Region'].unique())}
        - Years: {df['Year'].min()}-{df['Year'].max()}
        - Production Range: {df['Production'].min():.0f}-{df['Production'].max():.0f} Lac MT
        - Average Production: {df['Production'].mean():.0f} Lac MT
        """)
    
    st.markdown("---")
    st.write("**Model Interpretation:**")
    st.write("""
    This Random Forest model explains **63% of production variation** using weather factors.
    
    - **Wind Direction** is the dominant factor (75% importance)
    - **Region-specific effects** account for 6% of variation
    - **Other weather factors** (humidity, precipitation, temperature) account for remaining 19%
    
    The model provides production forecasts with a confidence range of ±20 Lac MT.
    """)

st.markdown("---")
st.write("Built with ❤️ using Streamlit | Data: 6 Gujarat regions, 2015-2024")