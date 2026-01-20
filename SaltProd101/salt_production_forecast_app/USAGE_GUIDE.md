# Salt Production Forecast App - Usage Guide

## 🚀 After Starting the Server on http://0.0.0.0:8001

### Quick Access Points

Once your server is running on `http://0.0.0.0:8001`, you can access:

1. **API Root**: http://0.0.0.0:8001/ or http://localhost:8001/
2. **API Documentation (Swagger UI)**: http://0.0.0.0:8001/docs or http://localhost:8001/docs
3. **Alternative API Docs (ReDoc)**: http://0.0.0.0:8001/redoc or http://localhost:8001/redoc
4. **Health Check**: http://0.0.0.0:8001/health or http://localhost:8001/health
5. **Frontend Application**: Open `frontend/index.html` in your browser (or serve it via a web server)

---

## 📋 Step-by-Step Usage Guide

### Option 1: Using the Web Frontend (Recommended)

1. **Open the Frontend**
   - Navigate to the `frontend` folder
   - Open `index.html` in your web browser
   - **Note**: The frontend expects the API at `http://127.0.0.1:8000` by default
   - If your server runs on port 8001, update `frontend/app.js` line 5:
     ```javascript
     const API_URL = 'http://127.0.0.1:8001';  // Change from 8000 to 8001
     ```

2. **Step 1: Select a Region**
   - Choose one of the 6 Gujarat salt production regions from the dropdown:
     - Kutch (76% of India's salt production)
     - Maliya (South Saurashtra coastal)
     - South Gujarat (Dhrangadhra/Kharaghoda)
     - Saurashtra (Jamnagar region)
     - Little Rann (Eco-sensitive zone)
     - Jamnagar (Coastal hub)

3. **Step 2: Fetch Weather Forecast**
   - Click "Fetch 5-Day Forecast" button
   - The app will:
     - Call OpenWeatherMap API
     - Fetch 5-day weather data (40 data points)
     - Aggregate into daily summaries
     - Display forecast summary, warnings, and 5-day breakdown
     - Save forecast to database

4. **Step 3: Make Production Prediction**
   - Click "Predict Production Change" button
   - The ML model will:
     - Extract 7 weather features
     - Scale features using trained scaler
     - Run logistic regression model
     - Predict: INCREASE (1) or DECREASE (0)
     - Show probability and confidence level
     - Display reasoning/analysis
     - Save prediction to database

5. **Step 4: View History**
   - Click "Region History" to see predictions for selected region
   - Click "All Predictions" to see all historical predictions

---

### Option 2: Using the API Directly (Swagger UI)

1. **Access Swagger UI**
   - Go to: http://0.0.0.0:8001/docs or http://localhost:8001/docs
   - Interactive API documentation with "Try it out" buttons

2. **Test Endpoints**

   **a) Get All Regions**
   - Endpoint: `GET /regions`
   - Click "Try it out" → "Execute"
   - Returns list of 6 regions with coordinates

   **b) Get Weather Forecast**
   - Endpoint: `GET /weather/{region_id}`
   - Click "Try it out"
   - Enter `region_id` (1-6)
   - Click "Execute"
   - Returns 5-day forecast with summary and warnings

   **c) Make Prediction**
   - Endpoint: `POST /predict`
   - Click "Try it out"
   - Request body example:
     ```json
     {
       "region_id": 1
     }
     ```
   - Click "Execute"
   - Returns prediction with probability and confidence

   **d) View History**
   - Endpoint: `GET /history` (all predictions)
   - Endpoint: `GET /history/{region_id}` (region-specific)

---

### Option 3: Using cURL or Python

#### Using cURL

```bash
# 1. Check health
curl http://localhost:8001/health

# 2. Get all regions
curl http://localhost:8001/regions

# 3. Get weather for region 1 (Kutch)
curl http://localhost:8001/weather/1

# 4. Make prediction for region 1
curl -X POST http://localhost:8001/predict \
  -H "Content-Type: application/json" \
  -d '{"region_id": 1}'

# 5. Get all prediction history
curl http://localhost:8001/history

# 6. Get history for region 1
curl http://localhost:8001/history/1
```

#### Using Python

```python
import requests

BASE_URL = "http://localhost:8001"

# 1. Check health
response = requests.get(f"{BASE_URL}/health")
print(response.json())

# 2. Get all regions
response = requests.get(f"{BASE_URL}/regions")
regions = response.json()
print(regions)

# 3. Get weather forecast for region 1
response = requests.get(f"{BASE_URL}/weather/1")
forecast = response.json()
print(forecast)

# 4. Make prediction
response = requests.post(
    f"{BASE_URL}/predict",
    json={"region_id": 1}
)
prediction = response.json()
print(prediction)

# 5. Get prediction history
response = requests.get(f"{BASE_URL}/history")
history = response.json()
print(history)
```

---

## 🔍 Understanding the Workflow

### Complete Prediction Flow

```
1. User selects region (ID 1-6)
   ↓
2. Fetch 5-day weather forecast
   - OpenWeatherMap API call
   - 40 data points (3-hour intervals)
   - Aggregated to 5 daily summaries
   ↓
3. Extract 7 ML features:
   - Wind Speed (max, averaged)
   - Relative Humidity (mean)
   - Precipitation (total sum)
   - Temperature Max (averaged)
   - Temperature Mean (averaged)
   - Temperature Min (averaged)
   - Wind Direction (dominant)
   ↓
4. Scale features using StandardScaler
   ↓
5. Run Logistic Regression model
   ↓
6. Get prediction:
   - Label: 0 (DECREASE) or 1 (INCREASE)
   - Probability: 0.0 to 1.0
   - Confidence: LOW / MEDIUM / HIGH
   ↓
7. Generate reasoning based on weather conditions
   ↓
8. Save to database
   ↓
9. Return result to user
```

---

## 📊 API Endpoints Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API information and endpoints list |
| GET | `/health` | Health check |
| GET | `/regions` | Get all 6 regions |
| GET | `/regions/{region_id}` | Get specific region details |
| GET | `/weather/{region_id}` | Get 5-day weather forecast |
| POST | `/predict` | Make production prediction |
| GET | `/history` | Get all predictions |
| GET | `/history/{region_id}` | Get predictions for region |
| GET | `/docs` | Swagger UI documentation |
| GET | `/redoc` | ReDoc documentation |

---

## 🎯 Example API Request/Response

### Get Weather Forecast

**Request:**
```bash
GET http://localhost:8001/weather/1
```

**Response:**
```json
{
  "region_id": 1,
  "region_name": "Kutch",
  "forecast_data": {
    "day_1": {
      "temp_max": 35.2,
      "temp_min": 28.5,
      "temp_mean": 31.8,
      "humidity": 45.0,
      "wind_speed": 18.5,
      "wind_direction": 270.0,
      "precipitation": 0.0
    },
    ...
  },
  "forecast_summary": "5-day forecast summary...",
  "optimal_conditions_met": true,
  "warnings": []
}
```

### Make Prediction

**Request:**
```bash
POST http://localhost:8001/predict
Content-Type: application/json

{
  "region_id": 1
}
```

**Response:**
```json
{
  "region_id": 1,
  "region_name": "Kutch",
  "prediction": 1,
  "prediction_label": "INCREASE",
  "probability": 0.75,
  "confidence": "HIGH",
  "reasoning": "Optimal conditions: Low humidity, moderate wind, no precipitation...",
  "prediction_saved": true,
  "saved_id": 42
}
```

---

## ⚠️ Important Notes

1. **Port Configuration**
   - Server runs on `0.0.0.0:8001` (accessible from all network interfaces)
   - Frontend defaults to `127.0.0.1:8000` - update if needed
   - Use `localhost:8001` or `127.0.0.1:8001` in browser

2. **API Key**
   - OpenWeatherMap API key is configured in `backend/config.py`
   - Default key: `f6c479d4f06b8dcb60d6b7bd854405cf`
   - Can be overridden via `.env` file: `OPENWEATHER_API_KEY=your_key`

3. **ML Models**
   - Models should be in `backend/ml/`:
     - `logistic_regression_model.pkl`
     - `scaler.pkl`
   - If missing, check the `main.py` in root for alternative paths

4. **Database**
   - SQLite database: `backend/database.db`
   - Auto-created on first run
   - Stores: regions, weather forecasts, predictions

5. **CORS**
   - Currently allows all origins (`*`)
   - For production, restrict to specific domains

---

## 🐛 Troubleshooting

### Frontend can't connect to API
- Check if server is running: `curl http://localhost:8001/health`
- Update `API_URL` in `frontend/app.js` to match your server port
- Check browser console for CORS errors

### Weather API fails
- Verify OpenWeatherMap API key is valid
- Check internet connection
- API has rate limits (free tier: 60 calls/minute)

### ML model not found
- Ensure model files exist in `backend/ml/`
- Check file paths in `backend/config.py`
- Verify model files are not corrupted

### Database errors
- Delete `backend/database.db` to reset
- Check file permissions
- Ensure SQLite is installed

---

## 📚 Next Steps

1. **Test the API** using Swagger UI at `/docs`
2. **Try the frontend** by opening `frontend/index.html`
3. **Make predictions** for different regions
4. **View history** to see past predictions
5. **Explore the code** to understand the ML model and data processing

---

## 🎓 Learning Resources

- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **OpenWeatherMap API**: https://openweathermap.org/api
- **Scikit-learn**: https://scikit-learn.org/
- **SQLAlchemy**: https://www.sqlalchemy.org/

---

**Happy Forecasting! 🌾📊**
