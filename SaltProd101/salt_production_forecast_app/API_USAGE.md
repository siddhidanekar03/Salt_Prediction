# Salt Production Forecast API - Direct Usage Guide

## 🚀 Quick Start

Your API is running on: **http://localhost:8001** (or http://0.0.0.0:8001)

---

## 📋 Method 1: Swagger UI (Easiest - No Code Required)

### Access Swagger UI
Open in browser: **http://localhost:8001/docs**

### How to Use:
1. **Click on any endpoint** (e.g., `GET /regions`)
2. **Click "Try it out"** button
3. **Enter parameters** (if needed)
4. **Click "Execute"**
5. **See the response** below

### Example: Get All Regions
1. Find `GET /regions` endpoint
2. Click "Try it out"
3. Click "Execute"
4. See JSON response with all 6 regions

---

## 📋 Method 2: cURL (Command Line)

### Prerequisites
- **Windows PowerShell**: See `POWERSHELL_API_GUIDE.md` for PowerShell-specific syntax
- **Windows Git Bash**: Use Unix-style commands below
- **Mac/Linux**: Use Terminal with commands below

**⚠️ PowerShell Note:** PowerShell uses backticks (`` ` ``) for line continuation, NOT backslashes (`\`). Use `Invoke-RestMethod` for best results in PowerShell.

### Examples

#### 1. Health Check
```bash
curl http://localhost:8001/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "service": "Salt Production Forecast API"
}
```

#### 2. Get All Regions
```bash
curl http://localhost:8001/regions
```

**Expected Response:**
```json
{
  "regions": [
    {
      "id": 1,
      "name": "Kutch",
      "latitude": 23.74,
      "longitude": 69.78,
      "description": "Great Rann - 76% of India's salt production",
      "salt_type": "Marine & Inland",
      "focus_area": "Khavda/Khimsar salt ponds"
    },
    ...
  ]
}
```

#### 3. Get Specific Region
```bash
curl http://localhost:8001/regions/1
```

#### 4. Get Weather Forecast for Region
```bash
curl http://localhost:8001/weather/1
```

**Response includes:**
- 5-day forecast data
- Forecast summary
- Warnings
- Optimal conditions status

#### 5. Make Prediction
```bash
curl -X POST http://localhost:8001/predict \
  -H "Content-Type: application/json" \
  -d "{\"region_id\": 1}"
```

**Windows PowerShell version (using Invoke-RestMethod - Recommended):**
```powershell
Invoke-RestMethod -Uri "http://localhost:8001/predict" `
    -Method Post `
    -ContentType "application/json" `
    -Body '{"region_id": 1}'
```

**Or using curl.exe (Windows 10+):**
```powershell
curl.exe -X POST http://localhost:8001/predict `
    -H "Content-Type: application/json" `
    -d '{\"region_id\": 1}'
```

**Note:** PowerShell uses backticks (`) for line continuation, NOT backslashes (\). See `POWERSHELL_API_GUIDE.md` for complete PowerShell examples.

**Expected Response:**
```json
{
  "region_id": 1,
  "region_name": "Kutch",
  "prediction": 1,
  "prediction_label": "INCREASE",
  "probability": 0.75,
  "confidence": "HIGH",
  "reasoning": "Optimal conditions: Low humidity, moderate wind...",
  "prediction_saved": true,
  "saved_id": 42
}
```

#### 6. Get All Prediction History
```bash
curl http://localhost:8001/history
```

#### 7. Get History for Specific Region
```bash
curl http://localhost:8001/history/1
```

---

## 📋 Method 3: Python (requests library)

### Install requests (if not installed)
```bash
pip install requests
```

### Complete Python Script

```python
import requests
import json

# Base URL
BASE_URL = "http://localhost:8001"

# 1. Health Check
print("=== Health Check ===")
response = requests.get(f"{BASE_URL}/health")
print(json.dumps(response.json(), indent=2))
print()

# 2. Get All Regions
print("=== All Regions ===")
response = requests.get(f"{BASE_URL}/regions")
regions = response.json()
print(json.dumps(regions, indent=2))
print()

# 3. Get Specific Region
print("=== Region 1 (Kutch) ===")
response = requests.get(f"{BASE_URL}/regions/1")
print(json.dumps(response.json(), indent=2))
print()

# 4. Get Weather Forecast
print("=== Weather Forecast for Region 1 ===")
response = requests.get(f"{BASE_URL}/weather/1")
forecast = response.json()
print(f"Region: {forecast['region_name']}")
print(f"Summary: {forecast['forecast_summary']}")
print(f"Warnings: {forecast['warnings']}")
print()

# 5. Make Prediction
print("=== Making Prediction ===")
response = requests.post(
    f"{BASE_URL}/predict",
    json={"region_id": 1}
)
prediction = response.json()
print(f"Region: {prediction['region_name']}")
print(f"Prediction: {prediction['prediction_label']}")
print(f"Probability: {prediction['probability']:.2%}")
print(f"Confidence: {prediction['confidence']}")
print(f"Reasoning: {prediction['reasoning']}")
print()

# 6. Get Prediction History
print("=== Prediction History ===")
response = requests.get(f"{BASE_URL}/history")
history = response.json()
print(f"Total predictions: {len(history['predictions'])}")
for pred in history['predictions'][:5]:  # Show first 5
    print(f"- {pred['region_name']}: {pred['prediction_label']} ({pred['probability']:.2%})")
```

### Save as `test_api.py` and run:
```bash
python test_api.py
```

---

## 📋 Method 4: JavaScript (Browser Console / Node.js)

### Browser Console (Chrome/Firefox DevTools)

Open browser console (F12) and paste:

```javascript
const API_URL = 'http://localhost:8001';

// 1. Health Check
fetch(`${API_URL}/health`)
  .then(r => r.json())
  .then(data => console.log('Health:', data));

// 2. Get All Regions
fetch(`${API_URL}/regions`)
  .then(r => r.json())
  .then(data => console.log('Regions:', data));

// 3. Get Weather Forecast
fetch(`${API_URL}/weather/1`)
  .then(r => r.json())
  .then(data => {
    console.log('Weather Forecast:', data);
    console.log('Summary:', data.forecast_summary);
  });

// 4. Make Prediction
fetch(`${API_URL}/predict`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({ region_id: 1 })
})
  .then(r => r.json())
  .then(data => {
    console.log('Prediction:', data);
    console.log(`Result: ${data.prediction_label} (${(data.probability * 100).toFixed(1)}%)`);
  });

// 5. Get History
fetch(`${API_URL}/history`)
  .then(r => r.json())
  .then(data => console.log('History:', data));
```

### Node.js Version

```javascript
const fetch = require('node-fetch'); // npm install node-fetch

const API_URL = 'http://localhost:8001';

async function testAPI() {
  // Health check
  const health = await fetch(`${API_URL}/health`).then(r => r.json());
  console.log('Health:', health);

  // Get regions
  const regions = await fetch(`${API_URL}/regions`).then(r => r.json());
  console.log('Regions:', regions);

  // Get weather
  const weather = await fetch(`${API_URL}/weather/1`).then(r => r.json());
  console.log('Weather:', weather.forecast_summary);

  // Make prediction
  const prediction = await fetch(`${API_URL}/predict`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ region_id: 1 })
  }).then(r => r.json());
  console.log('Prediction:', prediction.prediction_label);
}

testAPI();
```

---

## 📋 Method 5: Postman / HTTPie / Insomnia

### Postman Setup

1. **Create New Request**
2. **Set Method**: GET or POST
3. **Enter URL**: `http://localhost:8001/regions`
4. **For POST requests**:
   - Go to "Body" tab
   - Select "raw" and "JSON"
   - Enter: `{"region_id": 1}`
5. **Click Send**

### HTTPie (Modern cURL alternative)

Install: `pip install httpie`

```bash
# GET request
http GET localhost:8001/regions

# POST request
http POST localhost:8001/predict region_id:=1
```

---

## 📊 Complete API Reference

### Base URL
```
http://localhost:8001
```

### Endpoints

| Method | Endpoint | Description | Example |
|--------|----------|-------------|---------|
| GET | `/health` | Health check | `curl http://localhost:8001/health` |
| GET | `/` | API info | `curl http://localhost:8001/` |
| GET | `/regions` | All regions | `curl http://localhost:8001/regions` |
| GET | `/regions/{id}` | Specific region | `curl http://localhost:8001/regions/1` |
| GET | `/weather/{id}` | Weather forecast | `curl http://localhost:8001/weather/1` |
| POST | `/predict` | Make prediction | `curl -X POST ... -d '{"region_id":1}'` |
| GET | `/history` | All predictions | `curl http://localhost:8001/history` |
| GET | `/history/{id}` | Region history | `curl http://localhost:8001/history/1` |
| GET | `/docs` | Swagger UI | Open in browser |
| GET | `/redoc` | ReDoc docs | Open in browser |

---

## 🎯 Common Use Cases

### Use Case 1: Quick Prediction for Kutch Region

```bash
# Step 1: Get weather
curl http://localhost:8001/weather/1

# Step 2: Make prediction
curl -X POST http://localhost:8001/predict \
  -H "Content-Type: application/json" \
  -d '{"region_id": 1}'
```

### Use Case 2: Compare All Regions

```python
import requests

BASE_URL = "http://localhost:8001"

# Get all regions
regions = requests.get(f"{BASE_URL}/regions").json()["regions"]

# Get weather and prediction for each region
for region in regions:
    region_id = region["id"]
    print(f"\n=== {region['name']} ===")
    
    # Get weather
    weather = requests.get(f"{BASE_URL}/weather/{region_id}").json()
    print(f"Summary: {weather['forecast_summary'][:100]}...")
    
    # Make prediction
    pred = requests.post(f"{BASE_URL}/predict", json={"region_id": region_id}).json()
    print(f"Prediction: {pred['prediction_label']} ({pred['probability']:.2%})")
```

### Use Case 3: Monitor Prediction History

```python
import requests
from datetime import datetime

BASE_URL = "http://localhost:8001"

# Get all predictions
history = requests.get(f"{BASE_URL}/history").json()

# Analyze predictions
predictions = history["predictions"]
increases = sum(1 for p in predictions if p["prediction"] == 1)
decreases = sum(1 for p in predictions if p["prediction"] == 0)

print(f"Total Predictions: {len(predictions)}")
print(f"Increases: {increases}")
print(f"Decreases: {decreases}")

# Show recent predictions
print("\nRecent Predictions:")
for pred in predictions[:5]:
    date = datetime.fromisoformat(pred["prediction_date"].replace("Z", "+00:00"))
    print(f"{date.strftime('%Y-%m-%d %H:%M')} - {pred['region_name']}: {pred['prediction_label']}")
```

---

## 🔧 Troubleshooting

### Connection Refused
```bash
# Check if server is running
curl http://localhost:8001/health

# If fails, start server:
cd backend
uvicorn main:app --host 0.0.0.0 --port 8001
```

### CORS Errors (Browser)
- API has CORS enabled for all origins
- If issues persist, check server logs

### JSON Parsing Errors
- Ensure Content-Type header: `Content-Type: application/json`
- Check JSON syntax (use double quotes)

### Port Already in Use
```bash
# Use different port
uvicorn main:app --port 8002

# Update API_URL in your code
```

---

## 📝 Request/Response Examples

### GET /weather/1 Request
```bash
curl http://localhost:8001/weather/1
```

### GET /weather/1 Response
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
    "day_2": { ... },
    "day_3": { ... },
    "day_4": { ... },
    "day_5": { ... }
  },
  "forecast_summary": "5-day forecast shows optimal conditions...",
  "optimal_conditions_met": true,
  "warnings": []
}
```

### POST /predict Request
```json
{
  "region_id": 1
}
```

### POST /predict Response
```json
{
  "region_id": 1,
  "region_name": "Kutch",
  "prediction": 1,
  "prediction_label": "INCREASE",
  "probability": 0.75,
  "confidence": "HIGH",
  "reasoning": "Optimal conditions detected: Low humidity (45%), moderate wind speed (18.5 km/h), no precipitation expected.",
  "prediction_saved": true,
  "saved_id": 42
}
```

---

## 🎓 Tips

1. **Start with Swagger UI** - Easiest way to explore API
2. **Use cURL for quick tests** - Fast command-line testing
3. **Use Python for automation** - Best for scripts and data analysis
4. **Check `/docs` endpoint** - Always up-to-date API documentation
5. **Save responses** - Useful for debugging and analysis

---

**Happy API Testing! 🚀**
