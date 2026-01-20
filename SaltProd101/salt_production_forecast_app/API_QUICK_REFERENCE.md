# API Quick Reference Card

## 🌐 Base URL
```
http://localhost:8001
```

---

## 🚀 Quick Start

### 1. Check if API is running
```bash
curl http://localhost:8001/health
```

### 2. Get all regions
```bash
curl http://localhost:8001/regions
```

### 3. Get weather forecast
```bash
curl http://localhost:8001/weather/1
```

### 4. Make prediction
```bash
curl -X POST http://localhost:8001/predict \
  -H "Content-Type: application/json" \
  -d '{"region_id": 1}'
```

---

## 📋 All Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/regions` | GET | List all regions |
| `/regions/{id}` | GET | Get region details |
| `/weather/{id}` | GET | Get 5-day forecast |
| `/predict` | POST | Make prediction |
| `/history` | GET | All predictions |
| `/history/{id}` | GET | Region predictions |
| `/docs` | GET | Swagger UI (browser) |
| `/redoc` | GET | ReDoc docs (browser) |

---

## 🎯 Common Commands

### Python
```python
import requests

BASE = "http://localhost:8001"

# Get regions
regions = requests.get(f"{BASE}/regions").json()

# Get weather
weather = requests.get(f"{BASE}/weather/1").json()

# Make prediction
pred = requests.post(f"{BASE}/predict", json={"region_id": 1}).json()
```

### JavaScript (Browser)
```javascript
const API = 'http://localhost:8001';

// Get regions
fetch(`${API}/regions`).then(r => r.json()).then(console.log);

// Make prediction
fetch(`${API}/predict`, {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({region_id: 1})
}).then(r => r.json()).then(console.log);
```

### cURL
```bash
# Health
curl http://localhost:8001/health

# Regions
curl http://localhost:8001/regions

# Weather
curl http://localhost:8001/weather/1

# Prediction
curl -X POST http://localhost:8001/predict \
  -H "Content-Type: application/json" \
  -d '{"region_id": 1}'
```

---

## 📊 Region IDs

| ID | Region Name |
|----|-------------|
| 1 | Kutch |
| 2 | Maliya |
| 3 | South Gujarat |
| 4 | Saurashtra |
| 5 | Little Rann |
| 6 | Jamnagar |

---

## 🔧 Test Script

Run the included test script:
```bash
python test_api.py
```

---

## 📚 Full Documentation

- **Complete Guide**: `API_USAGE.md`
- **Usage Guide**: `USAGE_GUIDE.md`
- **Swagger UI**: http://localhost:8001/docs
