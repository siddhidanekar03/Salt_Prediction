"""
Database models for Salt Production Forecast Application
Defines the structure of tables: regions, weather_forecasts, predictions
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from config import DATABASE_URL

# Create base class for models
Base = declarative_base()

# Create database engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

# Create session maker
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Region(Base):
    """Region model - stores information about 6 Gujarat salt production regions"""
    __tablename__ = "regions"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True)
    latitude = Column(Float)
    longitude = Column(Float)
    description = Column(String(500))
    salt_type = Column(String(200))
    focus_area = Column(String(200))
    
    # Relationships
    forecasts = relationship("WeatherForecast", back_populates="region")
    predictions = relationship("Prediction", back_populates="region")


class WeatherForecast(Base):
    """WeatherForecast model - stores 5-day weather forecasts from OpenWeatherMap"""
    __tablename__ = "weather_forecasts"
    
    id = Column(Integer, primary_key=True, index=True)
    region_id = Column(Integer, ForeignKey("regions.id"), index=True)
    
    # 5-day forecast data (days 1-5)
    # Day 1
    day_1_temp_max = Column(Float)
    day_1_temp_min = Column(Float)
    day_1_temp_mean = Column(Float)
    day_1_humidity = Column(Float)
    day_1_wind_speed = Column(Float)
    day_1_wind_direction = Column(Float)
    day_1_precipitation = Column(Float)
    
    # Day 2
    day_2_temp_max = Column(Float)
    day_2_temp_min = Column(Float)
    day_2_temp_mean = Column(Float)
    day_2_humidity = Column(Float)
    day_2_wind_speed = Column(Float)
    day_2_wind_direction = Column(Float)
    day_2_precipitation = Column(Float)
    
    # Day 3
    day_3_temp_max = Column(Float)
    day_3_temp_min = Column(Float)
    day_3_temp_mean = Column(Float)
    day_3_humidity = Column(Float)
    day_3_wind_speed = Column(Float)
    day_3_wind_direction = Column(Float)
    day_3_precipitation = Column(Float)
    
    # Day 4
    day_4_temp_max = Column(Float)
    day_4_temp_min = Column(Float)
    day_4_temp_mean = Column(Float)
    day_4_humidity = Column(Float)
    day_4_wind_speed = Column(Float)
    day_4_wind_direction = Column(Float)
    day_4_precipitation = Column(Float)
    
    # Day 5
    day_5_temp_max = Column(Float)
    day_5_temp_min = Column(Float)
    day_5_temp_mean = Column(Float)
    day_5_humidity = Column(Float)
    day_5_wind_speed = Column(Float)
    day_5_wind_direction = Column(Float)
    day_5_precipitation = Column(Float)
    
    # Summary and metadata
    forecast_summary = Column(String(1000))
    forecast_date = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    region = relationship("Region", back_populates="forecasts")
    predictions = relationship("Prediction", back_populates="forecast")


class Prediction(Base):
    """Prediction model - stores production increase/decrease predictions"""
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    region_id = Column(Integer, ForeignKey("regions.id"), index=True)
    forecast_id = Column(Integer, ForeignKey("weather_forecasts.id"), index=True)
    
    # Prediction results
    prediction_label = Column(Integer)  # 0 = Decrease, 1 = Increase
    prediction_probability = Column(Float)  # 0.0 to 1.0
    confidence_level = Column(String(20))  # LOW, MEDIUM, HIGH
    
    # Reasoning and notes
    reasoning = Column(String(1000))
    user_notes = Column(String(500))
    
    # Timestamp
    prediction_date = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    region = relationship("Region", back_populates="predictions")
    forecast = relationship("WeatherForecast", back_populates="predictions")


def create_all_tables():
    """Create all tables in the database"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()