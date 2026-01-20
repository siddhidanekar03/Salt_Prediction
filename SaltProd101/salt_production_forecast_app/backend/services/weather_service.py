"""
Weather Service - Handles OpenWeatherMap API calls and data processing
Fetches 5-day forecast and aggregates into daily summaries
"""

import requests
import numpy as np
from datetime import datetime
from typing import Dict, List, Tuple
from config import OPENWEATHER_API_KEY, OPENWEATHER_BASE_URL, OPTIMAL_CONDITIONS, REGIONS


class WeatherService:
    """Service for fetching and processing weather data from OpenWeatherMap"""
    
    def __init__(self):
        self.api_key = OPENWEATHER_API_KEY
        self.base_url = OPENWEATHER_BASE_URL
    
    def fetch_5day_forecast(self, latitude: float, longitude: float) -> Dict:
        """
        Fetch 5-day weather forecast from OpenWeatherMap API
        
        API provides 40 data points (5 days × 8 times per day) with 3-hour intervals
        
        Args:
            latitude: Region latitude
            longitude: Region longitude
            
        Returns:
            Dictionary with raw API response
        """
        params = {
            "lat": latitude,
            "lon": longitude,
            "appid": self.api_key,
            "units": "metric"  # Use Celsius, m/s
        }
        
        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to fetch weather data: {str(e)}")
    
    def aggregate_5day_data(self, api_response: Dict) -> Dict:
        """
        Aggregate 40 data points into 5-day summary
        Converts 3-hourly data into daily averages and totals
        
        Returns:
            Dictionary with days 1-5 containing aggregated weather data
        """
        forecast_list = api_response.get("list", [])
        
        if not forecast_list or len(forecast_list) < 8:
            raise Exception("Insufficient forecast data from API")
        
        # Group data by day (8 points per day × 3 hours)
        days_data = {}
        
        for i in range(5):
            day_start = i * 8
            day_end = day_start + 8
            
            if day_end > len(forecast_list):
                break
            
            day_points = forecast_list[day_start:day_end]
            
            # Extract temperatures (average)
            temps_max = [p["main"].get("temp_max", 0) for p in day_points]
            temps_min = [p["main"].get("temp_min", 0) for p in day_points]
            temps = [p["main"].get("temp", 0) for p in day_points]
            
            # Extract humidity (average)
            humidities = [p["main"].get("humidity", 0) for p in day_points]
            
            # Extract wind speed (average) - convert m/s to km/h
            wind_speeds = [p["wind"].get("speed", 0) * 3.6 for p in day_points]
            
            # Extract wind direction (average)
            wind_dirs = [p["wind"].get("deg", 0) for p in day_points]
            
            # Extract precipitation (sum) - 3h rain
            precip_sum = sum([p.get("rain", {}).get("3h", 0) for p in day_points])
            
            # Calculate date
            dt_txt = day_points[0].get("dt_txt", "")
            
            days_data[f"day_{i+1}"] = {
                "date": dt_txt.split(" ")[0],
                "temp_max": round(np.mean(temps_max), 2),
                "temp_min": round(np.mean(temps_min), 2),
                "temp_mean": round(np.mean(temps), 2),
                "humidity": round(np.mean(humidities), 2),
                "wind_speed": round(np.mean(wind_speeds), 2),
                "wind_direction": round(np.mean(wind_dirs), 2),
                "precipitation": round(precip_sum, 2)
            }
        
        return days_data
    
    def generate_forecast_summary(self, days_data: Dict) -> Tuple[str, List[str], bool]:
        """
        Generate human-readable summary of 5-day forecast
        Evaluates conditions for salt production
        
        Returns:
            Tuple of (summary_text, warnings_list, optimal_conditions_met)
        """
        warnings = []
        summary_parts = []
        optimal_met = True
        
        # Analyze each day
        for day_num in range(1, 6):
            day_key = f"day_{day_num}"
            if day_key not in days_data:
                continue
            
            day = days_data[day_key]
            
            # Temperature check
            temp_mean = day["temp_mean"]
            temp_min, temp_max = OPTIMAL_CONDITIONS["temperature_range"]
            if temp_mean < temp_min:
                warnings.append(f"Day {day_num}: Temperature too cold ({temp_mean}°C)")
                optimal_met = False
            elif temp_mean > temp_max:
                warnings.append(f"Day {day_num}: Temperature too hot ({temp_mean}°C)")
                optimal_met = False
            
            # Humidity check
            humidity = day["humidity"]
            humidity_max = OPTIMAL_CONDITIONS["humidity_max"]
            if humidity > humidity_max:
                warnings.append(f"Day {day_num}: High humidity ({humidity}%) - slows evaporation")
                optimal_met = False
            
            # Wind speed check
            wind_speed = day["wind_speed"]
            wind_min, wind_max = OPTIMAL_CONDITIONS["wind_speed_optimal"]
            if wind_speed < wind_min:
                warnings.append(f"Day {day_num}: Low wind speed ({wind_speed} km/h)")
            elif wind_speed > wind_max:
                warnings.append(f"Day {day_num}: High wind speed ({wind_speed} km/h)")
            
            # Precipitation check
            precip = day["precipitation"]
            if precip > 0:
                warnings.append(f"Day {day_num}: RAIN ALERT! {precip}mm precipitation - halts production")
                optimal_met = False
        
        # Build summary
        avg_temp = np.mean([days_data[f"day_{i}"]["temp_mean"] for i in range(1, 6) if f"day_{i}" in days_data])
        avg_humidity = np.mean([days_data[f"day_{i}"]["humidity"] for i in range(1, 6) if f"day_{i}" in days_data])
        total_precip = sum([days_data[f"day_{i}"]["precipitation"] for i in range(1, 6) if f"day_{i}" in days_data])
        
        if optimal_met:
            summary_parts.append(f"Excellent conditions for salt production! Average temperature {avg_temp:.1f}°C, humidity {avg_humidity:.0f}%.")
        else:
            summary_parts.append(f"Mixed conditions. Average temperature {avg_temp:.1f}°C, humidity {avg_humidity:.0f}%.")
        
        if total_precip > 0:
            summary_parts.append(f"Total rainfall: {total_precip:.1f}mm across 5 days.")
        else:
            summary_parts.append("No rainfall expected - good for production.")
        
        if warnings:
            summary_parts.append(f"⚠️ Warnings: {len(warnings)} issues detected.")
        
        summary = " ".join(summary_parts)
        
        return summary, warnings, optimal_met


def get_weather_service():
    """Factory function to get WeatherService instance"""
    return WeatherService()