#!/usr/bin/env python3
"""
Kutch Weather Forecast to ML Model Prediction
Fetches weather forecast and runs predictions through logistic regression model
Works on Windows, Mac, and Linux
"""

import requests
import json
import sys
import joblib
import numpy as np
import pandas as pd
from datetime import datetime
from pathlib import Path

API_KEY = "f6c479d4f06b8dcb60d6b7bd854405cf"
BASE_URL = "https://api.openweathermap.org/data/2.5/forecast"

# Kutch, Gujarat coordinates
KUTCH_LAT = 23.915
KUTCH_LON = 70.367

# ==================== PATH CONFIGURATION ====================
# Change these paths to where your model files are located
# Windows example: r"C:\Users\YourName\Downloads\logistic_regression_model.pkl"
# Mac/Linux example: "/home/user/models/logistic_regression_model.pkl"

MODEL_PATH = Path(__file__).parent / "logistic_regression_model.pkl"
SCALER_PATH = Path(__file__).parent / "scaler.pkl"

# If files are in a different location, uncomment and update:
# MODEL_PATH = Path(r"C:\path\to\logistic_regression_model.pkl")
# SCALER_PATH = Path(r"C:\path\to\scaler.pkl")

print(f"🔍 Looking for model at: {MODEL_PATH}")
print(f"🔍 Looking for scaler at: {SCALER_PATH}")

# Check if files exist
if not MODEL_PATH.exists():
    print(f"❌ Model file not found: {MODEL_PATH}")
    print(f"   Please place 'logistic_regression_model.pkl' in: {MODEL_PATH.parent}")
    sys.exit(1)

if not SCALER_PATH.exists():
    print(f"❌ Scaler file not found: {SCALER_PATH}")
    print(f"   Please place 'scaler.pkl' in: {SCALER_PATH.parent}")
    sys.exit(1)

print("✅ Model files found!\n")

# Load model and scaler
try:
    model = joblib.load(str(MODEL_PATH))
    scaler = joblib.load(str(SCALER_PATH))
    print("✅ Model and scaler loaded successfully!\n")
except Exception as e:
    print(f"❌ Error loading model: {e}")
    sys.exit(1)

# ==================== MOCK FORECAST DATA ====================
MOCK_FORECAST = {
    "cod": "200",
    "message": 0,
    "cnt": 5,
    "list": [
        {
            "dt": 1736395200,
            "main": {
                "temp": 24.5,
                "feels_like": 22.8,
                "temp_min": 23.1,
                "temp_max": 26.2,
                "pressure": 1013,
                "humidity": 65
            },
            "weather": [{"id": 801, "main": "Clouds", "description": "few clouds", "icon": "02d"}],
            "clouds": {"all": 20},
            "wind": {"speed": 5.2, "deg": 340, "gust": 8.5},
            "visibility": 10000,
            "pop": 0.1,
            "dt_txt": "2026-01-09 12:00:00"
        },
        {
            "dt": 1736481600,
            "main": {
                "temp": 28.3,
                "feels_like": 27.1,
                "temp_min": 26.5,
                "temp_max": 29.8,
                "pressure": 1012,
                "humidity": 58
            },
            "weather": [{"id": 800, "main": "Clear", "description": "clear sky", "icon": "01d"}],
            "clouds": {"all": 0},
            "wind": {"speed": 6.1, "deg": 315, "gust": 9.2},
            "visibility": 10000,
            "pop": 0.0,
            "dt_txt": "2026-01-10 12:00:00"
        },
        {
            "dt": 1736568000,
            "main": {
                "temp": 22.1,
                "feels_like": 20.5,
                "temp_min": 20.8,
                "temp_max": 23.5,
                "pressure": 1014,
                "humidity": 72
            },
            "weather": [{"id": 802, "main": "Clouds", "description": "scattered clouds", "icon": "03n"}],
            "clouds": {"all": 40},
            "wind": {"speed": 4.8, "deg": 325, "gust": 7.9},
            "visibility": 10000,
            "pop": 0.2,
            "dt_txt": "2026-01-11 12:00:00"
        },
        {
            "dt": 1736654400,
            "main": {
                "temp": 26.7,
                "feels_like": 25.2,
                "temp_min": 24.9,
                "temp_max": 28.5,
                "pressure": 1011,
                "humidity": 62
            },
            "weather": [{"id": 500, "main": "Rain", "description": "light rain", "icon": "10d"}],
            "clouds": {"all": 60},
            "wind": {"speed": 7.2, "deg": 280, "gust": 10.5},
            "visibility": 8000,
            "pop": 0.5,
            "dt_txt": "2026-01-12 12:00:00"
        },
        {
            "dt": 1736740800,
            "main": {
                "temp": 25.3,
                "feels_like": 23.8,
                "temp_min": 23.5,
                "temp_max": 27.1,
                "pressure": 1015,
                "humidity": 68
            },
            "weather": [{"id": 803, "main": "Clouds", "description": "broken clouds", "icon": "04d"}],
            "clouds": {"all": 50},
            "wind": {"speed": 5.8, "deg": 330, "gust": 8.9},
            "visibility": 9500,
            "pop": 0.15,
            "dt_txt": "2026-01-13 12:00:00"
        }
    ],
    "city": {
        "id": 1271226,
        "name": "Kutch",
        "coord": {"lat": 23.915, "lon": 70.367},
        "country": "IN",
        "population": 0,
        "timezone": 19800,
        "sunrise": 1704058200,
        "sunset": 1704098400
    }
}

def extract_features(forecast_item):
    """
    Extract 7 features from weather forecast item for the model
    
    Expected features:
    1. wind_speed_10m_max (km/h) - convert from m/s
    2. relative_humidity_2m_mean (%)
    3. precipitation_sum (mm) - estimated from pop
    4. temperature_2m_max (°C)
    5. temperature_2m_mean (°C)
    6. temperature_2m_min (°C)
    7. wind_direction_10m_dominant (°)
    """
    
    main = forecast_item['main']
    wind = forecast_item['wind']
    
    # Convert wind speed from m/s to km/h (multiply by 3.6)
    wind_speed_kmh = wind['speed'] * 3.6
    
    # Get gust speed if available, otherwise use regular wind speed
    wind_speed_max = wind.get('gust', wind['speed']) * 3.6
    
    # Humidity (already in %)
    humidity = main['humidity']
    
    # Precipitation estimate based on probability of precipitation (pop)
    # Rough estimation: 0-1 probability -> 0-10mm
    pop = forecast_item.get('pop', 0)
    precipitation = pop * 10  # Simple linear mapping
    
    # Temperature values
    temp_max = main['temp_max']
    temp_mean = main['temp']  # Use current temp as mean
    temp_min = main['temp_min']
    
    # Wind direction (°)
    wind_direction = wind['deg']
    
    features = [
        wind_speed_max,
        humidity,
        precipitation,
        temp_max,
        temp_mean,
        temp_min,
        wind_direction
    ]
    
    return features

def get_forecast(use_mock=True):
    """Fetch forecast data from API or use mock data"""
    
    params = {
        "lat": KUTCH_LAT,
        "lon": KUTCH_LON,
        "appid": API_KEY,
        "units": "metric"
    }
    
    print(f"\n{'='*100}")
    print(f"🔍 KUTCH, GUJARAT - WEATHER FORECAST & PREDICTION")
    print(f"{'='*100}\n")
    
    print(f"📍 Coordinates: ({KUTCH_LAT}, {KUTCH_LON})")
    print(f"📊 Units: metric (Celsius, m/s, km/h)")
    if use_mock:
        print("📌 Using MOCK data (for testing)")
    print(f"🔗 API: {BASE_URL}\n")
    
    try:
        if use_mock:
            print("✅ Loaded mock forecast data\n")
            data = MOCK_FORECAST
        else:
            response = requests.get(BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            print("✅ Fetched real forecast data from API\n")
        
        # Process forecasts
        print(f"{'='*100}")
        print(f"📅 DAILY PREDICTIONS")
        print(f"{'='*100}\n")
        
        results = []
        
        for idx, forecast in enumerate(data['list'], 1):
            dt_txt = forecast['dt_txt']
            
            # Extract features
            features = extract_features(forecast)
            
            # Create DataFrame with feature names for proper scaling
            # Match exactly what scaler expects (with encoding fix)
            feature_names = [
                'wind_speed_10m_max (km/h)',
                'relative_humidity_2m_mean (%)',
                'precipitation_sum (mm)',
                'temperature_2m_max (Â°C)',
                'temperature_2m_mean (Â°C)',
                'temperature_2m_min (Â°C)',
                'wind_direction_10m_dominant (Â°)'
            ]
            
            df = pd.DataFrame([features], columns=feature_names)
            
            # Scale features (convert to numpy array to avoid feature name issues)
            scaled_features = scaler.transform(df.values)
            
            # Make prediction
            prediction = model.predict(scaled_features)[0]
            
            # Get probability
            try:
                probability = model.predict_proba(scaled_features)[0]
            except:
                # If predict_proba fails, create probability from decision function
                decision = model.decision_function(scaled_features)[0]
                # Convert to probability using sigmoid function
                prob_1 = 1 / (1 + np.exp(-decision))
                prob_0 = 1 - prob_1
                probability = np.array([prob_0, prob_1])
            
            print(f"Day {idx}: {dt_txt}")
            print(f"{'-'*100}")
            
            print(f"\n📊 EXTRACTED FEATURES:")
            print(f"  1. Wind Speed Max:        {features[0]:.2f} km/h")
            print(f"  2. Humidity (Mean):       {features[1]:.2f}%")
            print(f"  3. Precipitation Sum:     {features[2]:.2f} mm")
            print(f"  4. Temperature Max:       {features[3]:.2f}°C")
            print(f"  5. Temperature Mean:      {features[4]:.2f}°C")
            print(f"  6. Temperature Min:       {features[5]:.2f}°C")
            print(f"  7. Wind Direction:        {features[6]:.2f}°")
            
            print(f"\n🤖 MODEL PREDICTION:")
            class_label = "Class 1 ✅" if prediction == 1 else "Class 0"
            print(f"  Predicted Class:          {class_label}")
            print(f"  Probability Class 0:      {probability[0]:.4f} ({probability[0]*100:.2f}%)")
            print(f"  Probability Class 1:      {probability[1]:.4f} ({probability[1]*100:.2f}%)")
            print(f"  Confidence:               {max(probability)*100:.2f}%")
            
            results.append({
                'date': dt_txt,
                'prediction': int(prediction),
                'probability_0': probability[0],
                'probability_1': probability[1],
                'features': features
            })
            
            print(f"\n{'-'*100}\n")
        
        # Summary table
        print(f"{'='*100}")
        print(f"📋 SUMMARY TABLE")
        print(f"{'='*100}\n")
        
        summary_df = pd.DataFrame(results)
        summary_df = summary_df[['date', 'prediction', 'probability_0', 'probability_1']]
        summary_df.columns = ['Date', 'Prediction', 'P(Class 0)', 'P(Class 1)']
        print(summary_df.to_string(index=False))
        
        print(f"\n{'='*100}\n")
        
    except requests.exceptions.HTTPError as e:
        print(f"❌ HTTP Error: {e.response.status_code}")
        print(f"Response: {e.response.text}")
    except requests.exceptions.Timeout:
        print(f"❌ Timeout Error: Request took too long")
    except requests.exceptions.RequestException as e:
        print(f"❌ Request Error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    use_mock = True
    
    # Parse arguments
    for arg in sys.argv[1:]:
        if arg == "--real":
            use_mock = False
        elif arg == "--mock":
            use_mock = True
    
    if len(sys.argv) < 2:
        print("Usage: python weather_prediction.py [--real] [--mock]")
        print("\nExample:")
        print("  python weather_prediction.py --mock")
        print("  python weather_prediction.py --real")
        print("\nDefault: Uses --mock data")
        print("\n" + "="*100)
    
    get_forecast(use_mock)