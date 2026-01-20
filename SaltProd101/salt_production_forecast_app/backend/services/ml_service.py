"""
ML Service - Loads trained logistic regression model and makes predictions
Handles feature scaling and prediction logic
"""

import joblib
import numpy as np
from typing import Dict, Tuple
from config import MODEL_PATH, SCALER_PATH, ML_FEATURES, CONFIDENCE_THRESHOLDS


class MLService:
    """Service for machine learning predictions on salt production"""
    
    def __init__(self):
        """Initialize and load the trained model and scaler"""
        try:
            self.model = joblib.load(MODEL_PATH)
            self.scaler = joblib.load(SCALER_PATH)
        except FileNotFoundError as e:
            raise Exception(f"ML model files not found: {str(e)}. Make sure to copy logistic_regression_model.pkl and scaler.pkl to backend/ml/")
        except Exception as e:
            raise Exception(f"Failed to load ML model: {str(e)}")
    
    def prepare_features(self, forecast_data: Dict) -> np.ndarray:
        """
        Prepare features for model prediction
        Aggregates 5-day forecast into 7 features expected by the model
        
        Feature order (MUST be exact):
        1. wind_speed_10m_max (km/h)
        2. relative_humidity_2m_mean (%)
        3. precipitation_sum (mm)
        4. temperature_2m_max (°C)
        5. temperature_2m_mean (°C)
        6. temperature_2m_min (°C)
        7. wind_direction_10m_dominant (°)
        
        Args:
            forecast_data: Dictionary with day_1 through day_5 data
            
        Returns:
            Numpy array of shape (1, 7) ready for model prediction
        """
        try:
            # Extract data for each day (days 1-5)
            wind_speeds = []
            humidities = []
            precips = []
            temp_maxs = []
            temp_means = []
            temp_mins = []
            wind_dirs = []
            
            for day_num in range(1, 6):
                day_key = f"day_{day_num}"
                if day_key not in forecast_data:
                    continue
                
                day = forecast_data[day_key]
                wind_speeds.append(day.get("wind_speed", 0))
                humidities.append(day.get("humidity", 0))
                precips.append(day.get("precipitation", 0))
                temp_maxs.append(day.get("temp_max", 0))
                temp_means.append(day.get("temp_mean", 0))
                temp_mins.append(day.get("temp_min", 0))
                wind_dirs.append(day.get("wind_direction", 0))
            
            # Aggregate 5 days into 7 features
            # Note: As per your model analysis
            wind_speed_avg = np.mean(wind_speeds) if wind_speeds else 0
            humidity_avg = np.mean(humidities) if humidities else 0
            precip_sum = np.sum(precips) if precips else 0  # Sum for precipitation
            temp_max_avg = np.mean(temp_maxs) if temp_maxs else 0
            temp_mean_avg = np.mean(temp_means) if temp_means else 0
            temp_min_avg = np.mean(temp_mins) if temp_mins else 0
            wind_dir_avg = np.mean(wind_dirs) if wind_dirs else 0
            
            # Create feature array in exact order
            features = np.array([
                wind_speed_avg,
                humidity_avg,
                precip_sum,
                temp_max_avg,
                temp_mean_avg,
                temp_min_avg,
                wind_dir_avg
            ]).reshape(1, -1)
            
            return features
            
        except Exception as e:
            raise Exception(f"Failed to prepare features: {str(e)}")
    
    def predict(self, forecast_data: Dict) -> Tuple[int, float, str]:
        """
        Make prediction on salt production increase/decrease
        
        Args:
            forecast_data: Dictionary with 5-day aggregated weather data
            
        Returns:
            Tuple of (prediction_label, probability, confidence_level)
            prediction_label: 0 (Decrease) or 1 (Increase)
            probability: 0.0 to 1.0
            confidence_level: "LOW", "MEDIUM", or "HIGH"
        """
        try:
            # Prepare features
            features = self.prepare_features(forecast_data)
            
            # Scale features
            scaled_features = self.scaler.transform(features)
            
            # Make prediction
            prediction = self.model.predict(scaled_features)[0]
            
            # Get prediction probability
            probability = self.model.predict_proba(scaled_features)[0]
            
            # Get probability of the predicted class
            if prediction == 1:
                prob_value = probability[1]  # Probability of class 1 (Increase)
            else:
                prob_value = probability[0]  # Probability of class 0 (Decrease)
            
            # Determine confidence level
            confidence_level = self._get_confidence_level(prob_value)
            
            return int(prediction), float(prob_value), confidence_level
            
        except Exception as e:
            raise Exception(f"Prediction failed: {str(e)}")
    
    def _get_confidence_level(self, probability: float) -> str:
        """
        Determine confidence level based on probability
        
        Args:
            probability: Prediction probability (0.0-1.0)
            
        Returns:
            Confidence level: "LOW", "MEDIUM", or "HIGH"
        """
        if probability < 0.4:
            return "LOW"
        elif probability < 0.6:
            return "MEDIUM"
        else:
            return "HIGH"
    
    def generate_reasoning(self, forecast_data: Dict, prediction: int, probability: float) -> str:
        """
        Generate explanation for the prediction
        
        Args:
            forecast_data: 5-day weather data
            prediction: Model's prediction (0 or 1)
            probability: Probability of prediction
            
        Returns:
            String explaining the prediction reasoning
        """
        reasoning_parts = []
        
        # Analyze weather factors
        wind_speeds = [forecast_data[f"day_{i}"]["wind_speed"] for i in range(1, 6) if f"day_{i}" in forecast_data]
        humidities = [forecast_data[f"day_{i}"]["humidity"] for i in range(1, 6) if f"day_{i}" in forecast_data]
        precips = [forecast_data[f"day_{i}"]["precipitation"] for i in range(1, 6) if f"day_{i}" in forecast_data]
        temps = [forecast_data[f"day_{i}"]["temp_mean"] for i in range(1, 6) if f"day_{i}" in forecast_data]
        
        avg_wind = np.mean(wind_speeds) if wind_speeds else 0
        avg_humidity = np.mean(humidities) if humidities else 0
        total_precip = np.sum(precips) if precips else 0
        avg_temp = np.mean(temps) if temps else 0
        
        # Build reasoning based on factors
        if prediction == 1:
            reasoning_parts.append(f"PRODUCTION INCREASE predicted with {probability*100:.1f}% confidence.")
        else:
            reasoning_parts.append(f"PRODUCTION DECREASE predicted with {probability*100:.1f}% confidence.")
        
        reasoning_parts.append(f"Favorable factors: Average temperature {avg_temp:.1f}°C, humidity {avg_humidity:.0f}%, wind speed {avg_wind:.1f} km/h.")
        
        if total_precip > 0:
            reasoning_parts.append(f"⚠️ Risk factor: {total_precip:.1f}mm rainfall expected - may interrupt production.")
        
        if avg_humidity > 65:
            reasoning_parts.append("High humidity levels may slow evaporation process.")
        
        if avg_wind < 10:
            reasoning_parts.append("Low wind speeds - sub-optimal for salt crystallization.")
        elif avg_wind > 35:
            reasoning_parts.append("High winds - may cause operational challenges.")
        
        return " ".join(reasoning_parts)


def get_ml_service():
    """Factory function to get MLService instance"""
    return MLService()