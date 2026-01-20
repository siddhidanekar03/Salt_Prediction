from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import requests, joblib, os
import numpy as np
from collections import defaultdict, Counter

API_KEY = "f6c479d4f06b8dcb60d6b7bd854405cf"

app = FastAPI(title="Salt Prod 101 Forecast App", description="Forecast endpoints backed by a trained model.")

# Add CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 6 Gujarat Salt Production Regions
REGIONS = {
    1: {
        "id": 1,
        "name": "Kutch",
        "latitude": 23.74,
        "longitude": 69.78,
        "description": "Great Rann - 76% of India's salt production",
        "salt_type": "Marine & Inland",
        "focus_area": "Khavda/Khimsar salt ponds"
    },
    2: {
        "id": 2,
        "name": "Maliya",
        "latitude": 21.34,
        "longitude": 70.20,
        "description": "South Saurashtra - Coastal salt works",
        "salt_type": "Marine Salt",
        "focus_area": "Coastal evaporation ponds (Mithapur region)"
    },
    3: {
        "id": 3,
        "name": "South Gujarat",
        "latitude": 22.15,
        "longitude": 72.50,
        "description": "Dhrangadhra/Kharaghoda - Inland salt mines",
        "salt_type": "Inland Salt (Subsurface Brine)",
        "focus_area": "Kharaghoda - Salt mines"
    },
    4: {
        "id": 4,
        "name": "Saurashtra",
        "latitude": 22.47,
        "longitude": 70.06,
        "description": "Jamnagar region - Highest regional producer",
        "salt_type": "Marine Salt",
        "focus_area": "Jamnagar coastal salt pans"
    },
    5: {
        "id": 5,
        "name": "Little Rann",
        "latitude": 23.38,
        "longitude": 72.83,
        "description": "Little Rann of Kutch - Eco-sensitive zone",
        "salt_type": "Marine & Inland",
        "focus_area": "Central Little Rann"
    },
    6: {
        "id": 6,
        "name": "Jamnagar",
        "latitude": 22.47,
        "longitude": 70.07,
        "description": "Coastal hub and export center",
        "salt_type": "Marine Salt",
        "focus_area": "Jamnagar Port / Mithapur area"
    }
}

class PredictRequest(BaseModel):
    region: str
    features: List[float]

class PredictionRequest(BaseModel):
    region_id: int
    forecast_data: Optional[dict] = None

def api_key_auth(x_api_key: Optional[str] = Header(None)):
    # API key is optional for frontend compatibility
    if x_api_key and x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return None

def resolve_model_paths():
    # Fixed path provided by user
    fixed_base = r"C:\Users\Utsav.Khairnar\proj\Salt Prod 101\logistic_regression\logistic_model_output"
    fixed_scaler = os.path.join(fixed_base, "scaler.pkl")
    fixed_model = os.path.join(fixed_base, "logistic_regression_model.pkl")
    if os.path.exists(fixed_scaler) and os.path.exists(fixed_model):
        return fixed_scaler, fixed_model
    # Fallback search (simplified)
    base_default = r"C:\Users\Utsav.Khairnar\proj\Salt Prod 101\logistic_regression"
    base_path = os.environ.get("MODEL_OUTPUT_PATH", base_default)
    scaler_candidates = ["scaler.pkl", "scaler.joblib", "scaler_model.pkl"]
    model_candidates = ["logistic_regression_model.pkl", "logistic_model_output.pkl", "model.pkl"]
    scaler_path = None
    model_path = None
    search_paths = [base_path]
    def find_first(paths, names):
        for d in paths:
            for n in names:
                p = os.path.join(d, n)
                if os.path.exists(p):
                    return p
        return None
    scaler_path = find_first(search_paths, scaler_candidates)
    model_path = find_first(search_paths, model_candidates)
    if not scaler_path or not model_path:
        raise FileNotFoundError("Could not locate model files in base_path: {}".format(base_path))
    return scaler_path, model_path

@app.post("/predict")
async def predict(req: PredictionRequest):
    """Make production prediction based on weather forecast"""
    if req.region_id not in REGIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid region_id. Must be 1-6"
        )
    
    region_data = REGIONS[req.region_id]
    
    # If forecast_data is provided, use it; otherwise fetch weather
    if req.forecast_data:
        forecast_data = req.forecast_data
    else:
        # Fetch weather forecast
        lat, lon = region_data["latitude"], region_data["longitude"]
        api_key = "f6c479d4f06b8dcb60d6b7bd854405cf"
        url = f"http://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&units=metric&appid={api_key}"
        r = requests.get(url, timeout=10)
        if r.status_code != 200:
            raise HTTPException(status_code=502, detail="Failed to fetch weather data")
        
        data = r.json()
        forecasts = data.get("list", [])
        day_data = defaultdict(list)
        for entry in forecasts:
            day_str = entry.get("dt_txt", "")[:10] if "dt_txt" in entry else str(entry.get("dt", ""))[:8]
            main = entry.get("main", {})
            wind = entry.get("wind", {})
            rain = entry.get("rain", {}).get("3h", 0.0)
            day_features = {
                "wind_speed": wind.get("speed", 0.0) * 3.6,
                "humidity": main.get("humidity", 0.0),
                "precipitation": rain,
                "temp_max": main.get("temp_max", main.get("temp", 0.0)),
                "temp_mean": main.get("temp", 0.0),
                "temp_min": main.get("temp_min", main.get("temp", 0.0)),
                "wind_direction": wind.get("deg", 0.0)
            }
            day_data[day_str].append(day_features)
        
        forecast_data = {}
        sorted_days = sorted(day_data.keys())[:5]
        for idx, day in enumerate(sorted_days, 1):
            pts = day_data[day]
            forecast_data[f"day_{idx}"] = {
                "temp_max": max([p["temp_max"] for p in pts]) if pts else 0.0,
                "temp_min": min([p["temp_min"] for p in pts]) if pts else 0.0,
                "temp_mean": float(np.mean([p["temp_mean"] for p in pts])) if pts else 0.0,
                "humidity": float(np.mean([p["humidity"] for p in pts])) if pts else 0.0,
                "wind_speed": max([p["wind_speed"] for p in pts]) if pts else 0.0,
                "wind_direction": float(Counter([int(p["wind_direction"]) for p in pts]).most_common(1)[0][0]) if pts else 0.0,
                "precipitation": float(np.sum([p["precipitation"] for p in pts])) if pts else 0.0,
            }
    
    # Extract features for ML model
    try:
        # Aggregate 5-day data into 7 features
        wind_speeds = [forecast_data.get(f"day_{i}", {}).get("wind_speed", 0) for i in range(1, 6)]
        humidities = [forecast_data.get(f"day_{i}", {}).get("humidity", 0) for i in range(1, 6)]
        precips = [forecast_data.get(f"day_{i}", {}).get("precipitation", 0) for i in range(1, 6)]
        temp_maxs = [forecast_data.get(f"day_{i}", {}).get("temp_max", 0) for i in range(1, 6)]
        temp_means = [forecast_data.get(f"day_{i}", {}).get("temp_mean", 0) for i in range(1, 6)]
        temp_mins = [forecast_data.get(f"day_{i}", {}).get("temp_min", 0) for i in range(1, 6)]
        wind_dirs = [forecast_data.get(f"day_{i}", {}).get("wind_direction", 0) for i in range(1, 6)]
        
        features = np.array([[
            np.mean(wind_speeds) if wind_speeds else 0,
            np.mean(humidities) if humidities else 0,
            np.sum(precips) if precips else 0,
            np.mean(temp_maxs) if temp_maxs else 0,
            np.mean(temp_means) if temp_means else 0,
            np.mean(temp_mins) if temp_mins else 0,
            np.mean(wind_dirs) if wind_dirs else 0
        ]])
        
        # Load and run model
        scaler_path, model_path = resolve_model_paths()
        scaler = joblib.load(scaler_path)
        model = joblib.load(model_path)
        
        features_scaled = scaler.transform(features)
        prediction = model.predict(features_scaled)[0]
        probability = model.predict_proba(features_scaled)[0]
        
        prob_value = probability[1] if prediction == 1 else probability[0]
        
        # Determine confidence
        if prob_value < 0.4:
            confidence = "LOW"
        elif prob_value < 0.6:
            confidence = "MEDIUM"
        else:
            confidence = "HIGH"
        
        # Generate reasoning
        avg_temp = np.mean(temp_means) if temp_means else 0
        avg_humidity = np.mean(humidities) if humidities else 0
        total_precip = np.sum(precips) if precips else 0
        avg_wind = np.mean(wind_speeds) if wind_speeds else 0
        
        reasoning_parts = []
        if prediction == 1:
            reasoning_parts.append(f"PRODUCTION INCREASE predicted with {prob_value*100:.1f}% confidence.")
        else:
            reasoning_parts.append(f"PRODUCTION DECREASE predicted with {prob_value*100:.1f}% confidence.")
        reasoning_parts.append(f"Favorable factors: Average temperature {avg_temp:.1f}°C, humidity {avg_humidity:.0f}%, wind speed {avg_wind:.1f} km/h.")
        if total_precip > 0:
            reasoning_parts.append(f"⚠️ Risk factor: {total_precip:.1f}mm rainfall expected - may interrupt production.")
        if avg_humidity > 65:
            reasoning_parts.append("High humidity levels may slow evaporation process.")
        
        reasoning = " ".join(reasoning_parts)
        
        return {
            "region_id": req.region_id,
            "region_name": region_data["name"],
            "prediction": int(prediction),
            "prediction_label": "INCREASE" if prediction == 1 else "DECREASE",
            "probability": float(prob_value),
            "confidence": confidence,
            "reasoning": reasoning,
            "prediction_saved": False,  # No database in root version
            "saved_id": None
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@app.post("/forecast")
async def forecast(region: str, _auth: None = Depends(api_key_auth)):
    allowed = {
        "kutch": (23.7337, 69.8597),
        "little rann": (23.3370, 71.1192),
        "south gujarat": (21.1950, 72.8194),
        "jamnagar": (22.4707, 70.0577),
        "saurashtra": (21.5242, 70.4579),
        "maliya": (22.3400, 70.2667),
    }
    region_lc = region.strip().lower()
    if region_lc not in allowed:
        return JSONResponse(status_code=400, content={"error": f"Region not supported. Choose one of: {', '.join(allowed.keys())}"})
    lat, lon = allowed[region_lc]
    api_key = "f6c479d4f06b8dcb60d6b7bd854405cf"
    url = f"http://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&units=metric&appid={api_key}"
    r = requests.get(url, timeout=10)
    if r.status_code != 200:
        return JSONResponse(status_code=502, content={"error": "Failed to fetch weather data", "detail": r.text})
    data = r.json()
    forecasts = data.get("list", [])
    day_data = defaultdict(list)
    for entry in forecasts:
        day_str = entry.get("dt_txt", "")[:10] if "dt_txt" in entry else str(entry.get("dt", ""))[:8]
        main = entry.get("main", {})
        wind = entry.get("wind", {})
        rain = entry.get("rain", {}).get("3h", 0.0)
        day_features = {
            "wind_speed": wind.get("speed", 0.0),
            "humidity": main.get("humidity", 0.0),
            "precipitation": rain,
            "temp_max": main.get("temp_max", 0.0),
            "temp_mean": main.get("temp", 0.0),
            "temp_min": main.get("temp_min", 0.0),
            "wind_direction": wind.get("deg", 0.0)
        }
        day_data[day_str].append(day_features)
    features_5_days = []
    sorted_days = sorted(day_data.keys())[:5]
    for day in sorted_days:
        pts = day_data[day]
        features = [
            max([p["wind_speed"] for p in pts]),
            float(np.mean([p["humidity"] for p in pts])),
            float(np.sum([p["precipitation"] for p in pts])),
            max([p["temp_max"] for p in pts]),
            float(np.mean([p["temp_mean"] for p in pts])),
            min([p["temp_min"] for p in pts]),
            float(Counter([int(p["wind_direction"]) for p in pts]).most_common(1)[0][0]),
        ]
        features_5_days.append(features)
    try:
        scaler_path, model_path = resolve_model_paths()
        scaler = joblib.load(scaler_path)
        model = joblib.load(model_path)
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": f"Could not load model/scaler: {str(e)}"})
    features_scaled = scaler.transform(features_5_days)
    preds = model.predict(features_scaled)
    results = [
        {
            "day": i + 1,
            "weather_features": {
                "wind_speed_10m_max": features_5_days[i][0],
                "relative_humidity_2m_mean": features_5_days[i][1],
                "precipitation_sum": features_5_days[i][2],
                "temperature_2m_max": features_5_days[i][3],
                "temperature_2m_mean": features_5_days[i][4],
                "temperature_2m_min": features_5_days[i][5],
                "wind_direction_10m_dominant": features_5_days[i][6],
            },
            "will_increase": bool(val)
        }
        for i, val in enumerate(preds)
    ]
    return {"region": region_lc, "results": results}

@app.get("/")
async def root():
    return {
        "name": "Salt Production Forecast API",
        "version": "1.0.0",
        "description": "Predicts salt production changes in Gujarat regions",
        "regions": list(REGIONS.values()),
        "endpoints": {
            "get_regions": "GET /regions",
            "get_weather": "GET /weather/{region_id}",
            "make_prediction": "POST /predict",
            "make_forecast": "POST /forecast",
            "get_all_history": "GET /history",
            "get_region_history": "GET /history/{region_id}",
            "api_docs": "GET /docs",
            "api_redoc": "GET /redoc"
        }
    }

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "Salt Production Forecast API"
    }

@app.get("/regions")
async def get_all_regions():
    """Get all 6 Gujarat salt production regions"""
    return {"regions": list(REGIONS.values())}

@app.get("/regions/{region_id}")
async def get_region(region_id: int):
    """Get specific region details"""
    if region_id not in REGIONS:
        raise HTTPException(
            status_code=404,
            detail=f"Region {region_id} not found. Valid region IDs are 1-6."
        )
    return REGIONS[region_id]

@app.get("/weather/{region_id}")
async def get_weather(region_id: int):
    """Get 5-day weather forecast for a region"""
    if region_id not in REGIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid region_id. Must be 1-6"
        )
    
    region_data = REGIONS[region_id]
    lat, lon = region_data["latitude"], region_data["longitude"]
    api_key = "f6c479d4f06b8dcb60d6b7bd854405cf"
    url = f"http://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&units=metric&appid={api_key}"
    
    try:
        r = requests.get(url, timeout=10)
        if r.status_code != 200:
            return JSONResponse(status_code=502, content={"error": "Failed to fetch weather data", "detail": r.text})
        
        data = r.json()
        forecasts = data.get("list", [])
        day_data = defaultdict(list)
        
        for entry in forecasts:
            day_str = entry.get("dt_txt", "")[:10] if "dt_txt" in entry else str(entry.get("dt", ""))[:8]
            main = entry.get("main", {})
            wind = entry.get("wind", {})
            rain = entry.get("rain", {}).get("3h", 0.0)
            day_features = {
                "wind_speed": wind.get("speed", 0.0) * 3.6,  # Convert m/s to km/h
                "humidity": main.get("humidity", 0.0),
                "precipitation": rain,
                "temp_max": main.get("temp_max", main.get("temp", 0.0)),
                "temp_mean": main.get("temp", 0.0),
                "temp_min": main.get("temp_min", main.get("temp", 0.0)),
                "wind_direction": wind.get("deg", 0.0)
            }
            day_data[day_str].append(day_features)
        
        # Aggregate into 5 days
        forecast_data = {}
        sorted_days = sorted(day_data.keys())[:5]
        for idx, day in enumerate(sorted_days, 1):
            pts = day_data[day]
            forecast_data[f"day_{idx}"] = {
                "temp_max": max([p["temp_max"] for p in pts]) if pts else 0.0,
                "temp_min": min([p["temp_min"] for p in pts]) if pts else 0.0,
                "temp_mean": float(np.mean([p["temp_mean"] for p in pts])) if pts else 0.0,
                "humidity": float(np.mean([p["humidity"] for p in pts])) if pts else 0.0,
                "wind_speed": max([p["wind_speed"] for p in pts]) if pts else 0.0,
                "wind_direction": float(Counter([int(p["wind_direction"]) for p in pts]).most_common(1)[0][0]) if pts else 0.0,
                "precipitation": float(np.sum([p["precipitation"] for p in pts])) if pts else 0.0,
                "date": day
            }
        
        # Generate summary
        avg_temp = np.mean([forecast_data[f"day_{i}"]["temp_mean"] for i in range(1, 6)])
        total_precip = sum([forecast_data[f"day_{i}"]["precipitation"] for i in range(1, 6)])
        summary = f"5-day forecast: Avg temp {avg_temp:.1f}°C, Total precipitation {total_precip:.1f}mm"
        
        warnings = []
        if total_precip > 0:
            warnings.append(f"⚠️ {total_precip:.1f}mm precipitation expected - may affect production")
        
        return {
            "region_id": region_id,
            "region_name": region_data["name"],
            "forecast_data": forecast_data,
            "forecast_summary": summary,
            "optimal_conditions_met": total_precip == 0,
            "warnings": warnings
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch weather data: {str(e)}")

@app.get("/history")
async def get_all_history():
    """Get all prediction history (placeholder - returns empty for now)"""
    return {
        "region_id": None,
        "total_predictions": 0,
        "predictions": []
    }

@app.get("/history/{region_id}")
async def get_region_history(region_id: int):
    """Get prediction history for a specific region (placeholder - returns empty for now)"""
    if region_id not in REGIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid region_id. Must be 1-6"
        )
    return {
        "region_id": region_id,
        "total_predictions": 0,
        "predictions": []
    }
