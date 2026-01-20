"""
Predictions Routes - API endpoints for production predictions
POST /predict - Get production increase/decrease prediction for a region
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models.database import get_db
from services.database_service import get_db_service
from services.ml_service import get_ml_service
from services.weather_service import get_weather_service
from models.schemas import PredictionRequest, PredictionResponse, ForecastDataForPrediction
from config import REGIONS

router = APIRouter(prefix="/predict", tags=["Predictions"])


@router.post("", response_model=PredictionResponse)
def make_prediction(request: PredictionRequest, db: Session = Depends(get_db)):
    """
    Make production increase/decrease prediction based on 5-day weather forecast
    
    Args:
        request: Prediction request with region_id and optional forecast data
        
    Returns:
        Prediction result with probability and confidence level
    """
    # Validate region ID
    if request.region_id not in REGIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid region_id. Must be 1-6"
        )
    
    region_data = REGIONS[request.region_id]
    db_service = get_db_service()
    
    try:
        # Get forecast data
        if request.forecast_data:
            # Use provided forecast data
            forecast_data = {
                "day_1": request.forecast_data.dict(),
                "day_2": request.forecast_data.dict(),
                "day_3": request.forecast_data.dict(),
                "day_4": request.forecast_data.dict(),
                "day_5": request.forecast_data.dict(),
            }
            forecast_id = None
        elif request.forecast_id:
            # Get from database
            db_forecast = db_service.get_forecast_by_id(db, request.forecast_id)
            if not db_forecast:
                raise HTTPException(
                    status_code=404,
                    detail=f"Forecast {request.forecast_id} not found"
                )
            
            # Convert database forecast to forecast_data dictionary
            forecast_data = {
                "day_1": {
                    "temp_max": db_forecast.day_1_temp_max,
                    "temp_min": db_forecast.day_1_temp_min,
                    "temp_mean": db_forecast.day_1_temp_mean,
                    "humidity": db_forecast.day_1_humidity,
                    "wind_speed": db_forecast.day_1_wind_speed,
                    "wind_direction": db_forecast.day_1_wind_direction,
                    "precipitation": db_forecast.day_1_precipitation,
                },
                "day_2": {
                    "temp_max": db_forecast.day_2_temp_max,
                    "temp_min": db_forecast.day_2_temp_min,
                    "temp_mean": db_forecast.day_2_temp_mean,
                    "humidity": db_forecast.day_2_humidity,
                    "wind_speed": db_forecast.day_2_wind_speed,
                    "wind_direction": db_forecast.day_2_wind_direction,
                    "precipitation": db_forecast.day_2_precipitation,
                },
                "day_3": {
                    "temp_max": db_forecast.day_3_temp_max,
                    "temp_min": db_forecast.day_3_temp_min,
                    "temp_mean": db_forecast.day_3_temp_mean,
                    "humidity": db_forecast.day_3_humidity,
                    "wind_speed": db_forecast.day_3_wind_speed,
                    "wind_direction": db_forecast.day_3_wind_direction,
                    "precipitation": db_forecast.day_3_precipitation,
                },
                "day_4": {
                    "temp_max": db_forecast.day_4_temp_max,
                    "temp_min": db_forecast.day_4_temp_min,
                    "temp_mean": db_forecast.day_4_temp_mean,
                    "humidity": db_forecast.day_4_humidity,
                    "wind_speed": db_forecast.day_4_wind_speed,
                    "wind_direction": db_forecast.day_4_wind_direction,
                    "precipitation": db_forecast.day_4_precipitation,
                },
                "day_5": {
                    "temp_max": db_forecast.day_5_temp_max,
                    "temp_min": db_forecast.day_5_temp_min,
                    "temp_mean": db_forecast.day_5_temp_mean,
                    "humidity": db_forecast.day_5_humidity,
                    "wind_speed": db_forecast.day_5_wind_speed,
                    "wind_direction": db_forecast.day_5_wind_direction,
                    "precipitation": db_forecast.day_5_precipitation,
                },
            }
            forecast_id = request.forecast_id
        else:
            # Fetch current forecast
            weather_service = get_weather_service()
            api_response = weather_service.fetch_5day_forecast(
                region_data["latitude"],
                region_data["longitude"]
            )
            forecast_data = weather_service.aggregate_5day_data(api_response)
            
            # Save to database
            db_forecast = db_service.save_weather_forecast(
                db,
                region_id=request.region_id,
                forecast_data=forecast_data,
                forecast_summary="Auto-fetched for prediction"
            )
            forecast_id = db_forecast.id
        
        # Make ML prediction
        ml_service = get_ml_service()
        prediction_label, probability, confidence = ml_service.predict(forecast_data)
        
        # Generate reasoning
        reasoning = ml_service.generate_reasoning(
            forecast_data,
            prediction_label,
            probability
        )
        
        # Save prediction to database
        db_prediction = db_service.save_prediction(
            db,
            region_id=request.region_id,
            forecast_id=forecast_id or db_forecast.id,
            prediction_label=prediction_label,
            probability=probability,
            confidence_level=confidence,
            reasoning=reasoning
        )
        
        return {
            "region_id": request.region_id,
            "region_name": region_data["name"],
            "prediction": prediction_label,
            "prediction_label": "INCREASE" if prediction_label == 1 else "DECREASE",
            "probability": probability,
            "confidence": confidence,
            "reasoning": reasoning,
            "prediction_saved": True,
            "saved_id": db_prediction.id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(e)}"
        )