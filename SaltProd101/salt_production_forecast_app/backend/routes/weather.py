"""
Weather Routes - API endpoints for weather forecasts
GET /weather/{region_id} - Get 5-day weather forecast for a region
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models.database import get_db
from services.database_service import get_db_service
from services.weather_service import get_weather_service
from models.schemas import WeatherForecastResponse
from config import REGIONS

router = APIRouter(prefix="/weather", tags=["Weather"])


@router.get("/{region_id}", response_model=WeatherForecastResponse)
def get_weather_forecast(region_id: int, db: Session = Depends(get_db)):
    """
    Get 5-day weather forecast for a region from OpenWeatherMap
    
    Args:
        region_id: Region ID (1-6)
        
    Returns:
        5-day weather forecast with summary and warnings
    """
    # Validate region ID
    if region_id not in REGIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid region_id. Must be 1-6"
        )
    
    region_data = REGIONS[region_id]
    
    try:
        # Get weather service
        weather_service = get_weather_service()
        
        # Fetch 5-day forecast from OpenWeatherMap
        api_response = weather_service.fetch_5day_forecast(
            region_data["latitude"],
            region_data["longitude"]
        )
        
        # Aggregate 40 data points into 5-day summary
        forecast_data = weather_service.aggregate_5day_data(api_response)
        
        # Generate summary and warnings
        summary, warnings, optimal_met = weather_service.generate_forecast_summary(forecast_data)
        
        # Save to database
        db_service = get_db_service()
        db_forecast = db_service.save_weather_forecast(
            db,
            region_id=region_id,
            forecast_data=forecast_data,
            forecast_summary=summary
        )
        
        return {
            "region_id": region_id,
            "region_name": region_data["name"],
            "forecast_data": forecast_data,
            "forecast_summary": summary,
            "optimal_conditions_met": optimal_met,
            "warnings": warnings
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch weather data: {str(e)}"
        )