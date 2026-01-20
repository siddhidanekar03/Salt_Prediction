#!/usr/bin/env python3
"""
Salt Production Forecast API - Test Script
Run this script to test all API endpoints
"""

import requests
import json
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8001"

def print_section(title):
    """Print a formatted section header"""
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def test_health():
    """Test health endpoint"""
    print_section("1. Health Check")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        response.raise_for_status()
        data = response.json()
        print(f"✅ Status: {data.get('status', 'unknown')}")
        print(f"   Service: {data.get('service', 'unknown')}")
        return True
    except requests.exceptions.ConnectionError:
        print("❌ Error: Cannot connect to API")
        print(f"   Make sure server is running on {BASE_URL}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_regions():
    """Test regions endpoints"""
    print_section("2. Get All Regions")
    try:
        response = requests.get(f"{BASE_URL}/regions")
        response.raise_for_status()
        data = response.json()
        regions = data.get("regions", [])
        print(f"✅ Found {len(regions)} regions:")
        for region in regions:
            print(f"   [{region['id']}] {region['name']} - {region['description']}")
        return regions
    except Exception as e:
        print(f"❌ Error: {e}")
        return []

def test_region_detail(region_id=1):
    """Test specific region endpoint"""
    print_section(f"3. Get Region Details (ID: {region_id})")
    try:
        response = requests.get(f"{BASE_URL}/regions/{region_id}")
        response.raise_for_status()
        data = response.json()
        print(f"✅ Region: {data['name']}")
        print(f"   Coordinates: {data['latitude']}, {data['longitude']}")
        print(f"   Salt Type: {data['salt_type']}")
        print(f"   Focus Area: {data['focus_area']}")
        return data
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def test_weather(region_id=1):
    """Test weather forecast endpoint"""
    print_section(f"4. Get Weather Forecast (Region ID: {region_id})")
    try:
        print("⏳ Fetching weather data from OpenWeatherMap...")
        response = requests.get(f"{BASE_URL}/weather/{region_id}", timeout=30)
        response.raise_for_status()
        data = response.json()
        print(f"✅ Region: {data['region_name']}")
        print(f"   Summary: {data['forecast_summary'][:100]}...")
        print(f"   Optimal Conditions: {'✅ Yes' if data.get('optimal_conditions_met') else '❌ No'}")
        
        warnings = data.get('warnings', [])
        if warnings:
            print(f"   ⚠️  Warnings ({len(warnings)}):")
            for warning in warnings[:3]:
                print(f"      - {warning}")
        else:
            print("   ✅ No warnings")
        
        # Show first day forecast
        forecast_data = data.get('forecast_data', {})
        if 'day_1' in forecast_data:
            day1 = forecast_data['day_1']
            print(f"\n   Day 1 Forecast:")
            print(f"      Temp: {day1['temp_min']:.1f}°C - {day1['temp_max']:.1f}°C")
            print(f"      Humidity: {day1['humidity']:.1f}%")
            print(f"      Wind: {day1['wind_speed']:.1f} km/h")
            print(f"      Precipitation: {day1['precipitation']:.1f} mm")
        
        return data
    except requests.exceptions.Timeout:
        print("❌ Error: Request timed out (weather API may be slow)")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"   Response: {e.response.text[:200]}")
        return None

def test_prediction(region_id=1):
    """Test prediction endpoint"""
    print_section(f"5. Make Prediction (Region ID: {region_id})")
    try:
        print("⏳ Making prediction...")
        response = requests.post(
            f"{BASE_URL}/predict",
            json={"region_id": region_id},
            timeout=30
        )
        response.raise_for_status()
        data = response.json()
        
        print(f"✅ Region: {data['region_name']}")
        print(f"   Prediction: {data['prediction_label']} ({data['prediction']})")
        print(f"   Probability: {data['probability']:.2%}")
        print(f"   Confidence: {data['confidence']}")
        print(f"   Saved: {'✅ Yes' if data.get('prediction_saved') else '❌ No'}")
        
        reasoning = data.get('reasoning', '')
        if reasoning:
            print(f"\n   Reasoning: {reasoning[:150]}...")
        
        return data
    except Exception as e:
        print(f"❌ Error: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"   Response: {e.response.text[:200]}")
        return None

def test_history():
    """Test history endpoints"""
    print_section("6. Get Prediction History")
    try:
        response = requests.get(f"{BASE_URL}/history")
        response.raise_for_status()
        data = response.json()
        predictions = data.get("predictions", [])
        
        print(f"✅ Total Predictions: {len(predictions)}")
        
        if predictions:
            increases = sum(1 for p in predictions if p.get("prediction") == 1)
            decreases = sum(1 for p in predictions if p.get("prediction") == 0)
            print(f"   Increases: {increases}")
            print(f"   Decreases: {decreases}")
            
            print(f"\n   Recent Predictions (last 5):")
            for pred in predictions[:5]:
                date_str = pred.get("prediction_date", "")
                try:
                    if date_str:
                        date = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                        date_formatted = date.strftime("%Y-%m-%d %H:%M")
                    else:
                        date_formatted = "Unknown"
                except:
                    date_formatted = date_str
                
                label = pred.get("prediction_label", "UNKNOWN")
                prob = pred.get("probability", 0)
                region = pred.get("region_name", "Unknown")
                print(f"      [{date_formatted}] {region}: {label} ({prob:.2%})")
        else:
            print("   No predictions yet")
        
        return predictions
    except Exception as e:
        print(f"❌ Error: {e}")
        return []

def test_region_history(region_id=1):
    """Test region-specific history"""
    print_section(f"7. Get Region History (Region ID: {region_id})")
    try:
        response = requests.get(f"{BASE_URL}/history/{region_id}")
        response.raise_for_status()
        data = response.json()
        predictions = data.get("predictions", [])
        print(f"✅ Found {len(predictions)} predictions for this region")
        return predictions
    except Exception as e:
        print(f"❌ Error: {e}")
        return []

def main():
    """Run all API tests"""
    print("\n" + "="*60)
    print("  Salt Production Forecast API - Test Script")
    print("="*60)
    print(f"\nTesting API at: {BASE_URL}")
    print("Make sure the server is running!\n")
    
    # Test health first
    if not test_health():
        print("\n❌ Cannot connect to API. Please start the server first.")
        print(f"   Run: cd backend && uvicorn main:app --host 0.0.0.0 --port 8001")
        return
    
    # Run all tests
    regions = test_regions()
    
    if regions:
        # Test with first region
        test_region_detail(1)
        weather_data = test_weather(1)
        
        if weather_data:
            prediction = test_prediction(1)
        
        test_history()
        test_region_history(1)
    
    print_section("Test Complete")
    print("✅ All tests completed!")
    print(f"\n📚 API Documentation: {BASE_URL}/docs")
    print(f"📖 Alternative Docs: {BASE_URL}/redoc")

if __name__ == "__main__":
    main()
