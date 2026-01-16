from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
import numpy as np
import joblib
import os
import uvicorn

app = FastAPI(title="Salt Production Predictor API", version="1.0.0")

# CORS Middleware for Streamlit communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- LOAD MODELS (REFINED PATH) ---
current_dir = os.path.dirname(os.path.abspath(__file__))
# Moves up one level from 'api' folder to find 'Models'
model_path = os.path.normpath(os.path.join(current_dir, "..", "Models")) 

models = {}
expected_files = {
    "Random Forest": "random_forest.pkl",
    "XGBoost": "xgboost.pkl",
    "Linear (Ridge)": "logistic_regression.pkl"
}

print(f"🔍 Searching for models in: {model_path}")

for name, filename in expected_files.items():
    path = os.path.join(model_path, filename)
    if os.path.exists(path):
        try:
            models[name] = joblib.load(path)
            print(f"✅ Loaded: {name}")
        except Exception as e:
            print(f"❌ Error loading {name}: {e}")
    else:
        print(f"❌ Missing: {path}")

# --- SCHEMAS ---
class PredictionRequest(BaseModel):
    rainfall: float
    temperature: float
    humidity: float
    wind_speed: float
    year: int
    month: int
    salt_lag_1: float
    salt_lag_2: float
    salt_lag_3: float
    salt_lag_6: float
    salt_roll_mean_3: float
    salt_roll_mean_6: float

# --- ROUTES ---
@app.get("/")
async def root():
    return {"message": "🏭 Salt Production Predictor API", "docs": "/docs"}

@app.post("/predict_all")
async def predict_all(request: PredictionRequest):
    try:
        if not models:
            return {"error": "Models not loaded on server."}

        # --- FEATURE ENGINEERING (EXACTLY 20 FEATURES) ---
        quarter = (request.month - 1) // 3 + 1
        month_sin = np.sin(2 * np.pi * request.month / 12)
        month_cos = np.cos(2 * np.pi * request.month / 12)

        # 1. Prepare the numeric data (15 columns)
        # 2. Prepare the regional data (5 columns)
        # We assume Mumbai/other falls into one of these or you want to default to 'South Gujarat'
        features = np.array([
            request.rainfall,           # 1
            request.temperature,        # 2
            request.humidity,           # 3
            request.wind_speed,         # 4
            float(request.year),        # 5
            float(request.month),       # 6
            float(quarter),             # 7
            float(month_sin),           # 8
            float(month_cos),           # 9
            request.salt_lag_1,         # 10
            request.salt_lag_2,         # 11
            request.salt_lag_3,         # 12
            request.salt_lag_6,         # 13
            request.salt_roll_mean_3,   # 14
            request.salt_roll_mean_6,   # 15
            0.0, 0.0, 0.0, 0.0, 1.0     # 16-20: One-Hot Encoded regions
        ]).reshape(1, -1)

        # --- MATCHING COLUMN NAMES EXACTLY ---
        cols = [
            "rainfall", "temperature", "humidity", "wind_speed", "year", "month",
            "quarter", "month_sin", "month_cos", "salt_lag_1", "salt_lag_2",
            "salt_lag_3", "salt_lag_6", "salt_roll_mean_3", "salt_roll_mean_6",
            "region_kutch", "region_little_rann", "region_maliya", 
            "region_saurashtra", "region_south_gujarat"
        ]
        
        features_df = pd.DataFrame(features, columns=cols)

        preds = {}
        for name, mdl in models.items():
            pred_val = mdl.predict(features_df)[0]
            preds[name] = round(float(pred_val), 1)
        
        avg_pred = round(sum(preds.values()) / len(preds), 1)
        risk = "Low" if request.rainfall <= 50 else "High (Rain Interference)"
        
        return {
            "predictions": preds,
            "avg_prediction": avg_pred,
            "risk_level": risk,
            "models_found": len(preds)
        }
        
    except Exception as e:
        print(f"❌ Prediction error: {str(e)}")
        return {"error": str(e)}

if __name__ == "__main__":
    # Using string 'main:app' is better for Windows multiprocessing/reloading
    uvicorn.run("main:app", host="127.0.0.1", port=5000, reload=True)