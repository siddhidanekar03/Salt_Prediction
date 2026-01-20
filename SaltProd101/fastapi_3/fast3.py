"""
Salt Production Predictor - FastAPI with Retro UI
Uses simple SaltProductionApp class with SaltOS interface
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import joblib
import pandas as pd
import numpy as np
from datetime import datetime
from typing import List

# ============================================================================
# SALT PRODUCTION APP CLASS (Simple)
# ============================================================================

class SaltProductionApp:
    """Minimal app for production direction prediction"""
    
    def __init__(self):
        """Load the 3 required pickle files"""
        try:
            self.model = joblib.load('logistic_model.pkl')
            self.scaler = joblib.load('scaler.pkl')
            self.feature_cols = joblib.load('feature_cols.pkl')
            print("✓ App initialized with 3 files")
        except FileNotFoundError as e:
            print(f"✗ Error loading model files: {e}")
            raise
    
    def predict(self, daily_weather_df):
        """
        Predict production increase/decrease
        
        Input: DataFrame with 7 days of weather
        Columns: Temp_Max, Temp_Mean, Temp_Min, Humidity, Wind_Max, Rain
        
        Output: Dict with prediction and probability
        """
        
        # Step 1: Aggregate daily to weekly (15 features)
        weekly_features = {
            'temp_max_mean': daily_weather_df['Temp_Max'].mean(),
            'temp_max_std': daily_weather_df['Temp_Max'].std(),
            'temp_mean_mean': daily_weather_df['Temp_Mean'].mean(),
            'temp_mean_std': daily_weather_df['Temp_Mean'].std(),
            'temp_min_mean': daily_weather_df['Temp_Min'].mean(),
            'temp_min_std': daily_weather_df['Temp_Min'].std(),
            'humidity_mean': daily_weather_df['Humidity'].mean(),
            'humidity_std': daily_weather_df['Humidity'].std(),
            'humidity_max': daily_weather_df['Humidity'].max(),
            'wind_max_mean': daily_weather_df['Wind_Max'].mean(),
            'wind_max_std': daily_weather_df['Wind_Max'].std(),
            'wind_max_max': daily_weather_df['Wind_Max'].max(),
            'rain_total': daily_weather_df['Rain'].sum(),
            'rain_mean': daily_weather_df['Rain'].mean(),
            'rain_days': (daily_weather_df['Rain'] > 0).sum(),
        }
        
        # Step 2: Create DataFrame in correct column order
        X = pd.DataFrame([weekly_features])[self.feature_cols].fillna(0)
        
        # Step 3: Normalize using scaler
        X_scaled = self.scaler.transform(X)
        
        # Step 4: Predict
        prediction = self.model.predict(X_scaled)[0]
        probability = self.model.predict_proba(X_scaled)[0]
        
        return {
            'prediction': 'INCREASE' if prediction == 1 else 'DECREASE',
            'prob_increase': float(probability[1]),
            'prob_decrease': float(probability[0]),
            'confidence': float(max(probability))
        }

# ============================================================================
# INITIALIZE FASTAPI & APP
# ============================================================================

app = FastAPI(title="SaltOS - Salt Production Weather", version="1.0")

# Add CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load the simple app
try:
    salt_app = SaltProductionApp()
    print("✅ SaltProductionApp loaded successfully")
except Exception as e:
    print(f"❌ Failed to load app: {e}")
    salt_app = None

# ============================================================================
# REGIONS DATA
# ============================================================================

REGIONS_DATA = {
    "kutch": {
        "name": "Kutch",
        "emoji": "🏜️",
        "subregions": {
            "kutch_east": {"name": "Kutch (East)"},
            "kutch_west": {"name": "Kutch (West)"},
        }
    },
    "saurashtra": {
        "name": "Saurashtra",
        "emoji": "🌊",
        "subregions": {
            "bhavnagar": {"name": "Bhavnagar"},
            "amreli": {"name": "Amreli"},
            "porbandar": {"name": "Porbandar"},
        }
    },
    "little_rann": {
        "name": "Little Rann",
        "emoji": "🌅",
        "subregions": {
            "surendranagar": {"name": "Surendranagar"},
            "patan": {"name": "Patan"},
        }
    },
    "jamnagar": {
        "name": "Jamnagar",
        "emoji": "⚙️",
        "subregions": {
            "jamnagar_main": {"name": "Jamnagar"},
        }
    },
    "maliya": {
        "name": "Maliya",
        "emoji": "🏭",
        "subregions": {
            "maliya_main": {"name": "Maliya"},
        }
    },
    "south_gujarat": {
        "name": "South Gujarat",
        "emoji": "🏙️",
        "subregions": {
            "surat": {"name": "Surat"},
            "dahej": {"name": "Dahej"},
        }
    }
}

# Mock forecast data (5 days)
MOCK_FORECASTS = {
    "kutch_east": [
        {"date": "2026-01-09", "temp_max": 26.2, "temp_mean": 24.5, "temp_min": 23.1, "humidity": 65, "wind_max": 8.5, "rain": 0.1},
        {"date": "2026-01-10", "temp_max": 29.8, "temp_mean": 28.3, "temp_min": 26.5, "humidity": 58, "wind_max": 9.2, "rain": 0.0},
        {"date": "2026-01-11", "temp_max": 23.5, "temp_mean": 22.1, "temp_min": 20.8, "humidity": 72, "wind_max": 7.9, "rain": 0.2},
        {"date": "2026-01-12", "temp_max": 28.5, "temp_mean": 26.7, "temp_min": 24.9, "humidity": 62, "wind_max": 10.5, "rain": 0.5},
        {"date": "2026-01-13", "temp_max": 27.1, "temp_mean": 25.3, "temp_min": 23.5, "humidity": 68, "wind_max": 8.9, "rain": 0.15},
    ],
}

# ============================================================================
# PYDANTIC MODELS
# ============================================================================

class DailyWeather(BaseModel):
    date: str
    temp_max: float
    temp_mean: float
    temp_min: float
    humidity: float
    wind_max: float
    rain: float

class ProductionPrediction(BaseModel):
    production_trend: str
    trend_percentage: float
    reasoning: str
    favorable_days: int
    unfavorable_days: int

class SubregionPrediction(BaseModel):
    subregion: str
    region: str
    temp_max: float
    temp_mean: float
    temp_min: float
    humidity_mean: float
    wind_max: float
    rain_total: float
    prediction: str
    confidence: float
    production: ProductionPrediction
    daily_forecasts: List[DailyWeather]

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_forecast_data(subregion_key: str):
    """Get forecast data with variation by subregion"""
    base_data = list(MOCK_FORECASTS.values())[0]
    variation = len(subregion_key) % 3
    
    return [{
        "date": d["date"],
        "temp_max": d["temp_max"] + variation,
        "temp_mean": d["temp_mean"] + variation,
        "temp_min": d["temp_min"] + variation,
        "humidity": d["humidity"] + (len(subregion_key) % 5),
        "wind_max": d["wind_max"] + (len(subregion_key) % 2),
        "rain": d["rain"] + (len(subregion_key) % 10) * 0.01
    } for d in base_data]

def make_prediction_for_subregion(forecast_list):
    """Use SaltProductionApp to make prediction"""
    if salt_app is None:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    # Create DataFrame from forecast
    df = pd.DataFrame(forecast_list)
    df_renamed = df.rename(columns={
        'temp_max': 'Temp_Max',
        'temp_mean': 'Temp_Mean',
        'temp_min': 'Temp_Min',
        'humidity': 'Humidity',
        'wind_max': 'Wind_Max',
        'rain': 'Rain'
    })
    
    # Get prediction from app
    result = salt_app.predict(df_renamed)
    
    return result

def calculate_production_trend(forecast_list, prediction_result):
    """Calculate production trend details"""
    
    # Aggregate stats
    df = pd.DataFrame(forecast_list)
    temp_mean = df['temp_mean'].mean()
    humidity_mean = df['humidity'].mean()
    rain_total = df['rain'].sum()
    wind_max = df['wind_max'].max()
    
    # Calculate favorable days
    favorable_days = sum(1 for _, row in df.iterrows() if row['humidity'] < 70 and row['rain'] < 0.3)
    unfavorable_days = 5 - favorable_days
    
    # Determine trend
    if prediction_result['prediction'] == 'INCREASE':
        trend = "INCREASE"
        trend_pct = prediction_result['confidence'] * 100 * 0.5
    else:
        trend = "DECREASE"
        trend_pct = -prediction_result['confidence'] * 100 * 0.5
    
    # Generate reasoning
    if trend == "INCREASE":
        reasoning = f"Favorable conditions with temperature {temp_mean:.1f}°C and wind {wind_max:.1f} km/h"
    else:
        reasoning = f"Challenging conditions with high humidity {humidity_mean:.1f}% or rainfall {rain_total:.1f}mm"
    
    return {
        "production_trend": trend,
        "trend_percentage": float(trend_pct),
        "reasoning": reasoning,
        "favorable_days": favorable_days,
        "unfavorable_days": unfavorable_days
    }

# ============================================================================
# API ROUTES
# ============================================================================

@app.get("/api/regions")
def get_regions():
    """Get all regions with subregions"""
    return {
        "regions": [
            {
                "key": key,
                "name": data["name"],
                "emoji": data["emoji"],
                "subregions": [
                    {"key": sub_key, "name": sub_data["name"]}
                    for sub_key, sub_data in data["subregions"].items()
                ]
            }
            for key, data in REGIONS_DATA.items()
        ]
    }

@app.get("/api/predict/{region}/{subregion}", response_model=SubregionPrediction)
def predict_subregion(region: str, subregion: str):
    """Get prediction for a specific subregion"""
    
    if region not in REGIONS_DATA:
        raise HTTPException(status_code=404, detail=f"Region '{region}' not found")
    
    if subregion not in REGIONS_DATA[region]["subregions"]:
        raise HTTPException(status_code=404, detail=f"Subregion '{subregion}' not found")
    
    # Get forecast data
    forecast_list = get_forecast_data(subregion)
    daily_forecasts = [DailyWeather(**d) for d in forecast_list]
    
    # Make prediction
    prediction_result = make_prediction_for_subregion(forecast_list)
    
    # Calculate trend
    production = calculate_production_trend(forecast_list, prediction_result)
    
    # Aggregate stats
    df = pd.DataFrame(forecast_list)
    
    subregion_name = REGIONS_DATA[region]["subregions"][subregion]["name"]
    
    return SubregionPrediction(
        subregion=subregion_name,
        region=region,
        temp_max=float(df['temp_max'].max()),
        temp_mean=float(df['temp_mean'].mean()),
        temp_min=float(df['temp_min'].min()),
        humidity_mean=float(df['humidity'].mean()),
        wind_max=float(df['wind_max'].max()),
        rain_total=float(df['rain'].sum()),
        prediction=prediction_result['prediction'],
        confidence=prediction_result['confidence'],
        production=production,
        daily_forecasts=daily_forecasts
    )

@app.get("/health")
def health_check():
    """Health check"""
    return {
        "status": "healthy",
        "model_loaded": salt_app is not None,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/", response_class=HTMLResponse)
def serve_dashboard():
    """Serve the dashboard"""
    return HTML_DASHBOARD

# ============================================================================
# HTML DASHBOARD - Retro Macintosh Style
# ============================================================================

HTML_DASHBOARD = r"""<!DOCTYPE html>
<html class="light" lang="en">
<head>
    <meta charset="utf-8"/>
    <meta content="width=device-width, initial-scale=1.0" name="viewport"/>
    <title>SaltOS - Salt Production Dashboard</title>
    <script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>
    <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet"/>
    <link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap" rel="stylesheet"/>
    <script id="tailwind-config">
        tailwind.config = {
            darkMode: "class",
            theme: {
                extend: {
                    colors: {
                        "primary": "#136dec",
                        "background-light": "#f0f0f0",
                        "mac-gray": "#dcdcdc",
                        "mac-border": "#000000",
                    },
                    fontFamily: {
                        "display": ["Space Grotesk", "sans-serif"]
                    },
                },
            },
        }
    </script>
    <style type="text/tailwindcss">
        .mac-window {
            border: 1px solid #000;
            box-shadow: 2px 2px 0px #000;
        }
        .mac-titlebar {
            border-bottom: 1px solid #000;
        }
        .mac-button {
            border: 1px solid #000;
            box-shadow: 1px 1px 0px #000;
        }
        .mac-button:active {
            background-color: #000 !important;
            color: #fff !important;
        }
    </style>
</head>
<body class="bg-background-light font-display text-mac-border">
<header class="fixed top-0 left-0 right-0 z-50 flex h-6 items-center border-b border-mac-border bg-white px-4 text-xs font-bold">
    <div class="flex items-center gap-4">
        <span class="tracking-tight">🧂 SaltOS v1.0</span>
    </div>
    <div class="ml-auto flex items-center gap-2">
        <span class="material-symbols-outlined !text-sm">schedule</span>
        <span id="clock" class="uppercase">10:42 AM</span>
    </div>
</header>

<main class="container mx-auto mt-12 px-6 pb-12 max-w-[1200px]">
    <div class="mb-8 flex flex-col gap-2">
        <h1 class="text-4xl font-black tracking-tighter uppercase italic">Salt Production Forecast</h1>
        <p class="text-sm font-medium opacity-70">SaltOS 1.0 - Weather Intelligence System</p>
    </div>

    <div id="step1" class="space-y-6">
        <section class="mac-window bg-white overflow-hidden">
            <div class="flex items-center justify-between px-2 py-1 bg-white border-b border-mac-border">
                <div class="w-4 h-4 border border-mac-border bg-white flex items-center justify-center cursor-pointer hover:bg-mac-gray">
                    <div class="w-2 h-2 border border-mac-border"></div>
                </div>
                <div class="flex-1 mx-4 h-4 mac-titlebar flex items-center justify-center">
                    <span class="bg-white px-2 text-[10px] font-bold tracking-widest uppercase relative -top-0.5">Step 1: Select Region</span>
                </div>
                <div class="w-4 h-4"></div>
            </div>
            <div id="regionGrid" class="p-6 grid grid-cols-1 md:grid-cols-3 gap-6"></div>
        </section>
    </div>

    <div id="step2" class="hidden space-y-6">
        <section class="mac-window bg-white overflow-hidden">
            <div class="flex items-center justify-between px-2 py-1 bg-white border-b border-mac-border">
                <div class="w-4 h-4 border border-mac-border bg-white flex items-center justify-center cursor-pointer hover:bg-mac-gray">
                    <div class="w-2 h-2 border border-mac-border"></div>
                </div>
                <div class="flex-1 mx-4 h-4 mac-titlebar flex items-center justify-center">
                    <span class="bg-white px-2 text-[10px] font-bold tracking-widest uppercase relative -top-0.5">Step 2: Subregion Forecast Data</span>
                </div>
                <div class="w-4 h-4"></div>
            </div>
            <div id="resultsContainer" class="p-6"></div>
        </section>
        <button onclick="location.reload()" class="mac-button w-full bg-mac-gray py-2 px-4 text-xs font-bold uppercase hover:bg-white">↺ Select Another Region</button>
    </div>
</main>

<script>
    async function loadRegions() {
        try {
            const response = await fetch('/api/regions');
            if (!response.ok) throw new Error('API Error: ' + response.status);
            const data = await response.json();
            
            const grid = document.getElementById('regionGrid');
            grid.innerHTML = '';
            
            data.regions.forEach(region => {
                const btn = document.createElement('button');
                btn.className = 'mac-button bg-mac-gray hover:bg-white p-6 text-left';
                btn.innerHTML = `
                    <div style="font-weight: 900; font-size: 1.125rem; margin-bottom: 0.75rem;">${region.emoji} ${region.name}</div>
                    <div style="font-size: 0.875rem; opacity: 0.7;">${region.subregions.length} Subregion${region.subregions.length > 1 ? 's' : ''}</div>
                `;
                btn.onclick = () => selectRegion(region);
                grid.appendChild(btn);
            });
        } catch (error) {
            console.error('Error loading regions:', error);
            document.getElementById('regionGrid').innerHTML = `<div style="grid-column: 1/-1; background: #ff0000; color: white; padding: 1rem; border: 1px solid #000;">Error: ${error.message}</div>`;
        }
    }

    function selectRegion(region) {
        document.getElementById('step1').classList.add('hidden');
        document.getElementById('step2').classList.remove('hidden');
        
        const container = document.getElementById('resultsContainer');
        container.innerHTML = '<p style="text-align: center; font-weight: bold;">⏳ Fetching predictions...</p>';
        
        const promises = region.subregions.map(sub => 
            fetch(`/api/predict/${region.key}/${sub.key}`).then(r => r.json())
        );
        
        Promise.all(promises).then(results => {
            renderSubregions(region, results);
            window.scrollTo({top: 0, behavior: 'smooth'});
        }).catch(error => {
            container.innerHTML = `<div style="background: #ff0000; color: white; padding: 1rem; border: 1px solid #000;">Error: ${error.message}</div>`;
        });
    }

    function renderSubregions(region, results) {
        const container = document.getElementById('resultsContainer');
        let html = '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(500px, 1fr)); gap: 1.5rem;">';
        
        results.forEach(data => {
            const statusText = data.production.production_trend;
            const statusColor = data.production.production_trend === 'INCREASE' ? '#136dec' : '#ff0000';
            
            const dateStr = data.daily_forecasts[0].date;
            const dateObj = new Date(dateStr);
            const dayName = dateObj.toLocaleDateString('en-US', { weekday: 'long' });
            const monthDay = dateObj.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
            
            html += `
            <div class="mac-window bg-white overflow-hidden">
                <div class="flex items-center justify-between px-3 py-2 bg-mac-gray border-b border-mac-border">
                    <div>
                        <div class="font-bold text-base">${data.subregion}</div>
                        <div class="text-xs opacity-70">${dayName}, ${monthDay}</div>
                    </div>
                    <div style="color: ${statusColor}; font-weight: 900; font-size: 1.5rem; text-align: right;">
                        <div style="font-size: 0.75rem; color: #000; font-weight: bold; margin-bottom: 4px;">${statusText}</div>
                        <div style="font-size: 1.25rem;">${data.production.trend_percentage > 0 ? '+' : ''}${data.production.trend_percentage.toFixed(1)}%</div>
                    </div>
                </div>
                <div class="p-4">
                    <table class="w-full border-collapse text-xs">
                        <thead>
                            <tr class="border-b border-mac-border bg-mac-gray">
                                <th class="px-3 py-2 text-left border-r border-mac-border font-bold text-sm">Metric</th>
                                <th class="px-3 py-2 text-left border-r border-mac-border font-bold text-sm">Value</th>
                                <th class="px-3 py-2 text-left font-bold text-sm">Status</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr class="border-b border-mac-border hover:bg-mac-gray/50">
                                <td class="px-3 py-2 border-r border-mac-border text-sm font-semibold">Temperature</td>
                                <td class="px-3 py-2 border-r border-mac-border font-mono text-sm">${data.temp_mean.toFixed(1)}°C</td>
                                <td class="px-3 py-2 text-sm">${data.temp_mean > 25 ? 'Warm' : 'Cool'}</td>
                            </tr>
                            <tr class="border-b border-mac-border hover:bg-mac-gray/50">
                                <td class="px-3 py-2 border-r border-mac-border text-sm font-semibold">Humidity</td>
                                <td class="px-3 py-2 border-r border-mac-border font-mono text-sm">${data.humidity_mean.toFixed(1)}%</td>
                                <td class="px-3 py-2 text-sm">${data.humidity_mean < 75 ? 'Optimal' : 'High'}</td>
                            </tr>
                            <tr class="border-b border-mac-border hover:bg-mac-gray/50">
                                <td class="px-3 py-2 border-r border-mac-border text-sm font-semibold">Wind Speed</td>
                                <td class="px-3 py-2 border-r border-mac-border font-mono text-sm">${data.wind_max.toFixed(1)} km/h</td>
                                <td class="px-3 py-2 text-sm">${data.wind_max > 15 ? 'Strong' : 'Moderate'}</td>
                            </tr>
                            <tr class="border-b border-mac-border hover:bg-mac-gray/50">
                                <td class="px-3 py-2 border-r border-mac-border text-sm font-semibold">Rainfall</td>
                                <td class="px-3 py-2 border-r border-mac-border font-mono text-sm">${data.rain_total.toFixed(2)} mm</td>
                                <td class="px-3 py-2 text-sm">${data.rain_total < 5 ? 'Low' : 'High'}</td>
                            </tr>
                            <tr class="hover:bg-mac-gray/50">
                                <td class="px-3 py-2 border-r border-mac-border text-sm font-bold">Prediction</td>
                                <td class="px-3 py-2 border-r border-mac-border font-mono text-sm">${data.prediction}</td>
                                <td class="px-3 py-2"><span class="mac-button bg-primary text-white px-2 py-1 text-xs font-bold">${(data.confidence * 100).toFixed(0)}%</span></td>
                            </tr>
                        </tbody>
                    </table>
                    
                    <div class="mt-4 p-3 bg-mac-gray border border-mac-border">
                        <div class="font-bold text-sm uppercase mb-2">Production Forecast</div>
                        <div class="text-sm mb-2">
                            <div style="color: ${statusColor}; font-weight: 900; font-size: 1.125rem; margin-bottom: 4px;">${statusText}</div>
                        </div>
                        <div class="text-xs italic mb-2">${data.production.reasoning}</div>
                        <div class="text-xs font-semibold">Favorable Days: ${data.production.favorable_days}/5</div>
                    </div>
                </div>
            </div>
            `;
        });
        
        html += '</div>';
        container.innerHTML = html;
    }

    function updateClock() {
        const now = new Date();
        document.getElementById('clock').textContent = now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
    }
    updateClock();
    setInterval(updateClock, 1000);

    loadRegions();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    import uvicorn
    print("🧂 SaltOS v1.0 - Starting...")
    print("📊 Dashboard: http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)