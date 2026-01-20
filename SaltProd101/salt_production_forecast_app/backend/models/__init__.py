"""
Models package
Exports: Database models and Pydantic schemas
"""

from models.database import Region, WeatherForecast, Prediction, create_all_tables, get_db
from models.schemas import (
    RegionResponse,
    RegionsResponse,
    WeatherForecastResponse,
    PredictionRequest,
    PredictionResponse,
    ForecastDataForPrediction,
    HistoryResponse,
    PredictionHistory,
)

__all__ = [
    # Database models
    "Region",
    "WeatherForecast",
    "Prediction",
    "create_all_tables",
    "get_db",
    # Pydantic schemas
    "RegionResponse",
    "RegionsResponse",
    "WeatherForecastResponse",
    "PredictionRequest",
    "PredictionResponse",
    "ForecastDataForPrediction",
    "HistoryResponse",
    "PredictionHistory",
]