# Salt Production Forecast System

A FastAPI backend application for predicting salt production increases/decreases based on weather forecasts in Gujarat regions.

## 📋 Overview

This application uses machine learning (Logistic Regression) to predict salt production changes in 6 major salt-producing regions of Gujarat, India. It integrates with OpenWeatherMap API to fetch 5-day weather forecasts and processes them to make production predictions.

## 🌍 6 Gujarat Salt Production Regions

1. **Kutch** (23.74°N, 69.78°E)
   - Great Rann of Kutch
   - Produces 76% of India's salt
   - Largest salt-producing region

2. **Maliya** (21.34°N, 70.20°E)
   - South Saurashtra coastal area
   - Marine salt production
   - Mithapur region salt works

3. **South Gujarat** (22.15°N, 72.50°E)
   - Dhrangadhra/Kharaghoda
   - Inland salt mines
   - Subsurface brine extraction

4. **Saurashtra** (22.47°N, 70.06°E)
   - Jamnagar region
   - Highest regional producer
   - Major processing hub

5. **Little Rann** (23.38°N, 72.83°E)
   - Little Rann of Kutch
   - Eco-sensitive zone
   - Mixed production

6. **Jamnagar** (22.47°N, 70.07°E)
   - Coastal hub
   - Export center
   - Port facilities

## Features

- **Weather Forecasting**: Fetches 5-day weather from OpenWeatherMap (40 data points)
- **Data Aggregation**: Aggregates 3-hourly data into daily summaries
- **ML Predictions**: Uses trained Logistic Regression model
- **Confidence Assessment**: Provides LOW/MEDIUM/HIGH confidence levels
- **Database Storage**: SQLite persistence of forecasts and predictions
- **REST API**: Full-featured API with automatic documentation
- **Error Handling**: Comprehensive error messages and validation
- **CORS Enabled**: Works with frontend applications

## Quick Start

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)

### Installation

1. **Create virtual environment:**
   ```bash
   python -m venv venv
   ```

2. **Activate virtual environment:**
   ```bash
   # Windows PowerShell
   venv\Scripts\Activate.ps1
   
   # Windows CMD
   venv\Scripts\activate.bat
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Copy ML models:**
   ```bash
   # From your trained models location
   cp /path/to/logistic_regression_model.pkl backend/ml/
   cp /path/to/scaler.pkl backend/ml/
   ```

5. **Run backend:**
   ```bash
   cd backend
   uvicorn main:app --reload
   ```

6. **Access API:**
   - API Docs: http://127.0.0.1:8000/docs
   - ReDoc: http://127.0.0.1:8000/redoc
   - API Root: http://127.0.0.1:8000/

## 📡 API Endpoints

### Regions
- `GET /regions` - Get all 6 regions
- `GET /regions/{region_id}` - Get specific region

### Weather
- `GET /weather/{region_id}` - Get 5-day forecast and save to database

### Predictions
- `POST /predict` - Make production prediction based on weather data

### History
- `GET /history` - Get all past predictions
- `GET /history/{region_id}` - Get predictions for specific region

### Info
- `GET /` - API information
- `GET /health` - Health check
- `GET /docs` - Interactive API documentation (Swagger UI)
- `GET /redoc` - Alternative API documentation (ReDoc)

## 📊 Machine Learning Model

### Model Type
- **Algorithm**: Logistic Regression (Binary Classification)
- **Training Data**: Historical weather and salt production data

### Input Features (7)
1. **Wind Speed** (km/h) - Maximum wind speed, averaged over 5 days
2. **Relative Humidity** (%) - Mean humidity, averaged over 5 days
3. **Precipitation** (mm) - Total rainfall, summed over 5 days
4. **Temperature Max** (°C) - Maximum temperature, averaged over 5 days
5. **Temperature Mean** (°C) - Mean temperature, averaged over 5 days
6. **Temperature Min** (°C) - Minimum temperature, averaged over 5 days
7. **Wind Direction** (degrees) - Dominant direction, averaged over 5 days

### Output
- **Prediction**: 0 (Production Decrease) or 1 (Production Increase)
- **Probability**: 0.0 to 1.0
- **Confidence**: LOW, MEDIUM, or HIGH

## 🌤️ Weather Data Processing

### OpenWeatherMap API
- **Endpoint**: 5-day / 3-hour forecast
- **Data Points**: 40 (5 days × 8 times per day)
- **Interval**: 3 hours between each data point
- **Parameters**: Temperature, humidity, wind, precipitation, clouds

### Data Aggregation
```
Raw API Data (40 points)
    ↓
Aggregate 8 points per day
    ↓
Daily Averages: Temp, Humidity, Wind, Direction
    ↓
Daily Total: Precipitation
    ↓
5-Day Summary
```

## 💾 Database Schema

### Tables

**regions**
- id (PK)
- name
- latitude
- longitude
- description
- salt_type
- focus_area

**weather_forecasts**
- id (PK)
- region_id (FK)
- day_1_5 data (temp_max, temp_min, temp_mean, humidity, wind_speed, wind_direction, precipitation)
- forecast_summary
- forecast_date
- created_at

**predictions**
- id (PK)
- region_id (FK)
- forecast_id (FK)
- prediction_label (0 or 1)
- prediction_probability (0.0-1.0)
- confidence_level
- reasoning
- user_notes
- prediction_date

## 🔧 Configuration

All configuration is in `.env` file:

```
OPENWEATHER_API_KEY=your_api_key
DATABASE_URL=sqlite:///./database.db
DEBUG=True
HOST=127.0.0.1
PORT=8000
MODEL_PATH=./ml/logistic_regression_model.pkl
SCALER_PATH=./ml/scaler.pkl
```

## 📁 Project Structure

```
salt_production_forecast/
├── backend/
│   ├── main.py                  # FastAPI application
│   ├── config.py                # Configuration constants
│   ├── __init__.py              # Package init
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── database.py          # SQLAlchemy models
│   │   └── schemas.py           # Pydantic schemas
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── regions.py
│   │   ├── weather.py
│   │   ├── predictions.py
│   │   └── history.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── weather_service.py   # OpenWeatherMap integration
│   │   ├── ml_service.py        # ML predictions
│   │   └── database_service.py  # Database operations
│   │
│   ├── ml/
│   │   ├── logistic_regression_model.pkl
│   │   └── scaler.pkl
│   │
│   └── database.db              # SQLite database (auto-created)
│
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── app.js
│
├── .env                         # Environment variables
├── .gitignore                   # Git ignore rules
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## Workflow

1. **User selects region** → Get region ID
2. **Fetch weather forecast** → Call `GET /weather/{region_id}`
3. **API fetches data** → OpenWeatherMap API
4. **Aggregate data** → Convert 40 points to 5-day summary
5. **Save forecast** → Store in database
6. **Make prediction** → Call `POST /predict`
7. **Process features** → Extract 7 features from forecast
8. **Scale features** → Use trained StandardScaler
9. **Run model** → Logistic Regression prediction
10. **Save result** → Store in database
11. **Display result** → Show prediction + confidence to user

## Testing

### Using Swagger UI
1. Open http://127.0.0.1:8000/docs
2. Try each endpoint with the interactive interface

### Using cURL

```bash
# Get all regions
curl http://127.0.0.1:8000/regions

# Get forecast for region 1 (Kutch)
curl http://127.0.0.1:8000/weather/1

# Make prediction for region 1
curl -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"region_id": 1}'

# Get prediction history
curl http://127.0.0.1:8000/history
```

### Using Python

```python
import requests

# Get regions
response = requests.get("http://127.0.0.1:8000/regions")
print(response.json())

# Get weather
response = requests.get("http://127.0.0.1:8000/weather/1")
print(response.json())

# Make prediction
response = requests.post("http://127.0.0.1:8000/predict", json={"region_id": 1})
print(response.json())
```

## Troubleshooting

### Issue: "ML model files not found"
**Solution**: Copy `logistic_regression_model.pkl` and `scaler.pkl` to `backend/ml/` folder

### Issue: "Connection refused" on OpenWeatherMap
**Solution**: Check API key in `.env` file is correct

### Issue: "Port 8000 already in use"
**Solution**: Use different port: `uvicorn main:app --port 8001`

### Issue: "Database locked"
**Solution**: Delete `backend/database.db` and restart (creates fresh database)

## Optimal Conditions for Salt Production

Based on the application analysis:

- **Temperature**: 25-40°C (optimal)
- **Humidity**: Less than 60% (lower is better)
- **Wind Speed**: 15-30 km/h (optimal for evaporation)
- **Precipitation**: 0 mm (no rain)
- **Wind Direction**: Consistent (measured in degrees)

## API Key

Get your OpenWeatherMap API key:
1. Visit https://openweathermap.org/api
2. Sign up for free account
3. Create API key
4. Add to `.env` file: `OPENWEATHER_API_KEY=your_key`

Current key in `.env`: `f6c479d4f06b8dcb60d6b7bd854405cf`

## 📚 Dependencies

- **fastapi**: Web framework
- **uvicorn**: ASGI server
- **sqlalchemy**: Database ORM
- **scikit-learn**: Machine learning
- **requests**: HTTP library
- **pydantic**: Data validation
- **python-dotenv**: Environment variables

See `requirements.txt` for full list with versions.

## Deployment

For production deployment:

1. Set `DEBUG=False` in `.env`
2. Use proper WSGI server (gunicorn)
3. Set up database (PostgreSQL recommended)
4. Configure CORS for specific domains
5. Use HTTPS
6. Set up logging
7. Configure monitoring

##  License

This project is for educational and research purposes.

## Author

**Utsav Khairnar**

## Acknowledgments

- OpenWeatherMap for weather data
- scikit-learn for ML libraries
- FastAPI for web framework

## 📧Support

For issues or questions, check the `/docs` endpoint or review the code comments.

---

**Version**: 1.0.0  
**Last Updated**: January 2026  
**Status**: Production Ready ✅