"""
Configuration file for Salt Production Forecast Application
Contains all constants, API keys, and settings
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# API Configuration
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "f6c479d4f06b8dcb60d6b7bd854405cf")
OPENWEATHER_BASE_URL = "https://api.openweathermap.org/data/2.5/forecast"

# Database Configuration
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./database.db")

# FastAPI Configuration
DEBUG = os.getenv("DEBUG", "True").lower() == "true"
HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", 8000))

# ML Model Configuration
MODEL_PATH = os.getenv("MODEL_PATH", "./ml/logistic_regression_model.pkl")
SCALER_PATH = os.getenv("SCALER_PATH", "./ml/scaler.pkl")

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

# Feature names for ML model (in order)
ML_FEATURES = [
    "wind_speed_10m_max",
    "relative_humidity_2m_mean",
    "precipitation_sum",
    "temperature_2m_max",
    "temperature_2m_mean",
    "temperature_2m_min",
    "wind_direction_10m_dominant"
]

# Confidence level thresholds
CONFIDENCE_THRESHOLDS = {
    "LOW": (0.0, 0.4),
    "MEDIUM": (0.4, 0.6),
    "HIGH": (0.6, 1.0)
}

# Optimal conditions for salt production
OPTIMAL_CONDITIONS = {
    "temperature_range": (25, 40),  # Celsius
    "humidity_max": 60,  # Percentage
    "wind_speed_optimal": (15, 30),  # km/h
    "precipitation_max": 0  # mm
}