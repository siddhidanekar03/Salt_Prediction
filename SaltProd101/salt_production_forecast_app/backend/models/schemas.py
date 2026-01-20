"""
Pydantic schemas for API request/response validation
Defines data structures for FastAPI endpoints
"""

from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime


# ============================================================================
# Region Schemas
# ============================================================================

class RegionResponse(BaseModel):
    """Single region response"""
    id: int
    name: str
    latitude: float
    longitude: float
    description: str
    salt_type: str
    focus_area: str


class RegionsResponse(BaseModel):
    """Response containing all regions"""
    regions: List[RegionResponse]


# ============================================================================
# Weather Forecast Schemas
# ============================================================================

class DayForecast(BaseModel):
    """Single day weather forecast data"""
    temp_max: float
    temp_min: float
    temp_mean: float
    humidity: float
    wind_speed: float
    wind_direction: float
    precipitation: float
    date: Optional[str] = None


class WeatherForecastResponse(BaseModel):
    """5-day weather forecast response"""
    region_id: int
    region_name: str
    forecast_data: Dict[str, DayForecast]  # day_1, day_2, ..., day_5
    forecast_summary: str
    optimal_conditions_met: bool
    warnings: List[str]


# ============================================================================
# Prediction Schemas
# ============================================================================

class ForecastDataForPrediction(BaseModel):
    """Forecast data structure for prediction request"""
    wind_speed_10m_max: float
    relative_humidity_2m_mean: float
    precipitation_sum: float
    temperature_2m_max: float
    temperature_2m_mean: float
    temperature_2m_min: float
    wind_direction_10m_dominant: float


class PredictionRequest(BaseModel):
    """Request body for making predictions"""
    region_id: int
    forecast_data: Optional[ForecastDataForPrediction] = None
    forecast_id: Optional[int] = None


class PredictionResponse(BaseModel):
    """Prediction result response"""
    region_id: int
    region_name: str
    prediction: int  # 0 = Decrease, 1 = Increase
    prediction_label: str  # "DECREASE" or "INCREASE"
    probability: float  # 0.0 to 1.0
    confidence: str  # "LOW", "MEDIUM", or "HIGH"
    reasoning: str
    prediction_saved: bool
    saved_id: int


# ============================================================================
# History Schemas
# ============================================================================

class PredictionHistory(BaseModel):
    """Single prediction history entry"""
    id: int
    region_name: str
    prediction: int
    prediction_label: str
    probability: float
    confidence: str
    prediction_date: datetime
    reasoning: Optional[str] = None


class HistoryResponse(BaseModel):
    """Response containing prediction history"""
    region_id: Optional[int] = None
    total_predictions: int
    predictions: List[PredictionHistory]
