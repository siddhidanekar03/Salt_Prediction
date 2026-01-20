"""
Database Service - Handles all database operations
CRUD operations for regions, forecasts, and predictions
"""

from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from models.database import Region, WeatherForecast, Prediction
from config import REGIONS


class DatabaseService:
    """Service for database operations"""
    
    @staticmethod
    def initialize_regions(db: Session) -> None:
        """Initialize database with 6 Gujarat regions"""
        # Check if regions already exist
        existing_regions = db.query(Region).count()
        if existing_regions > 0:
            return
        
        # Add 6 regions
        for region_id, region_data in REGIONS.items():
            region = Region(
                id=region_id,
                name=region_data["name"],
                latitude=region_data["latitude"],
                longitude=region_data["longitude"],
                description=region_data["description"],
                salt_type=region_data["salt_type"],
                focus_area=region_data["focus_area"]
            )
            db.add(region)
        
        db.commit()
    
    @staticmethod
    def get_all_regions(db: Session) -> List[Region]:
        """Get all 6 regions"""
        return db.query(Region).all()
    
    @staticmethod
    def get_region_by_id(db: Session, region_id: int) -> Optional[Region]:
        """Get region by ID"""
        return db.query(Region).filter(Region.id == region_id).first()
    
    @staticmethod
    def save_weather_forecast(
        db: Session,
        region_id: int,
        forecast_data: dict,
        forecast_summary: str
    ) -> WeatherForecast:
        """Save weather forecast to database"""
        
        # Extract day data
        day_1 = forecast_data.get("day_1", {})
        day_2 = forecast_data.get("day_2", {})
        day_3 = forecast_data.get("day_3", {})
        day_4 = forecast_data.get("day_4", {})
        day_5 = forecast_data.get("day_5", {})
        
        # Create forecast object
        forecast = WeatherForecast(
            region_id=region_id,
            # Day 1
            day_1_temp_max=day_1.get("temp_max"),
            day_1_temp_min=day_1.get("temp_min"),
            day_1_temp_mean=day_1.get("temp_mean"),
            day_1_humidity=day_1.get("humidity"),
            day_1_wind_speed=day_1.get("wind_speed"),
            day_1_wind_direction=day_1.get("wind_direction"),
            day_1_precipitation=day_1.get("precipitation"),
            # Day 2
            day_2_temp_max=day_2.get("temp_max"),
            day_2_temp_min=day_2.get("temp_min"),
            day_2_temp_mean=day_2.get("temp_mean"),
            day_2_humidity=day_2.get("humidity"),
            day_2_wind_speed=day_2.get("wind_speed"),
            day_2_wind_direction=day_2.get("wind_direction"),
            day_2_precipitation=day_2.get("precipitation"),
            # Day 3
            day_3_temp_max=day_3.get("temp_max"),
            day_3_temp_min=day_3.get("temp_min"),
            day_3_temp_mean=day_3.get("temp_mean"),
            day_3_humidity=day_3.get("humidity"),
            day_3_wind_speed=day_3.get("wind_speed"),
            day_3_wind_direction=day_3.get("wind_direction"),
            day_3_precipitation=day_3.get("precipitation"),
            # Day 4
            day_4_temp_max=day_4.get("temp_max"),
            day_4_temp_min=day_4.get("temp_min"),
            day_4_temp_mean=day_4.get("temp_mean"),
            day_4_humidity=day_4.get("humidity"),
            day_4_wind_speed=day_4.get("wind_speed"),
            day_4_wind_direction=day_4.get("wind_direction"),
            day_4_precipitation=day_4.get("precipitation"),
            # Day 5
            day_5_temp_max=day_5.get("temp_max"),
            day_5_temp_min=day_5.get("temp_min"),
            day_5_temp_mean=day_5.get("temp_mean"),
            day_5_humidity=day_5.get("humidity"),
            day_5_wind_speed=day_5.get("wind_speed"),
            day_5_wind_direction=day_5.get("wind_direction"),
            day_5_precipitation=day_5.get("precipitation"),
            # Summary
            forecast_summary=forecast_summary,
            forecast_date=datetime.utcnow()
        )
        
        db.add(forecast)
        db.commit()
        db.refresh(forecast)
        
        return forecast
    
    @staticmethod
    def save_prediction(
        db: Session,
        region_id: int,
        forecast_id: int,
        prediction_label: int,
        probability: float,
        confidence_level: str,
        reasoning: str
    ) -> Prediction:
        """Save prediction to database"""
        
        prediction = Prediction(
            region_id=region_id,
            forecast_id=forecast_id,
            prediction_label=prediction_label,
            prediction_probability=probability,
            confidence_level=confidence_level,
            reasoning=reasoning,
            prediction_date=datetime.utcnow()
        )
        
        db.add(prediction)
        db.commit()
        db.refresh(prediction)
        
        return prediction
    
    @staticmethod
    def get_predictions_by_region(db: Session, region_id: int, limit: int = 20) -> List[Prediction]:
        """Get predictions for a specific region"""
        return db.query(Prediction)\
            .filter(Prediction.region_id == region_id)\
            .order_by(Prediction.prediction_date.desc())\
            .limit(limit)\
            .all()
    
    @staticmethod
    def get_all_predictions(db: Session, limit: int = 100) -> List[Prediction]:
        """Get all predictions from database"""
        return db.query(Prediction)\
            .order_by(Prediction.prediction_date.desc())\
            .limit(limit)\
            .all()
    
    @staticmethod
    def get_forecast_by_id(db: Session, forecast_id: int) -> Optional[WeatherForecast]:
        """Get weather forecast by ID"""
        return db.query(WeatherForecast).filter(WeatherForecast.id == forecast_id).first()


def get_db_service():
    """Factory function to get DatabaseService instance"""
    return DatabaseService()