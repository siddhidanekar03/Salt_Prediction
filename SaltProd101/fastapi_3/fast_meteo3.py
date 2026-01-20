"""Salt Production Weather + Prediction with Wind Direction"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import openmeteo_requests, requests_cache, pandas as pd, numpy as np, urllib3, joblib
from retry_requests import retry

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

try:
    model, scaler, feature_cols = joblib.load('logistic_model.pkl'), joblib.load('scaler.pkl'), joblib.load('feature_cols.pkl')
    print("✅ ML Model loaded")
except:
    print("⚠️ Using fallback prediction")
    model = scaler = feature_cols = None

cache_session = requests_cache.CachedSession('.cache', expire_after=3600)
cache_session.verify = False
openmeteo = openmeteo_requests.Client(session=retry(cache_session, retries=5, backoff_factor=0.2))

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

REGIONS = {
    "kutch": {"name": "Kutch", "subregions": {"kutch_main": {"name": "Kutch", "lat": 23.915, "lon": 70.3669}}},
    "saurashtra": {"name": "Saurashtra", "subregions": {"porbandar": {"name": "Porbandar", "lat": 21.6406, "lon": 69.6060}, "amreli": {"name": "Amreli", "lat": 21.6032, "lon": 71.2221}, "bhavnagar": {"name": "Bhavnagar", "lat": 21.7728, "lon": 72.1549}, "jamnagar": {"name": "Jamnagar", "lat": 22.4707, "lon": 70.0577}}},
    "little_rann": {"name": "Little Rann of Kutch", "subregions": {"patan": {"name": "Patan", "lat": 23.9200, "lon": 72.0700}, "surendranagar": {"name": "Surendranagar", "lat": 22.7284, "lon": 71.6371}}},
    "maliya": {"name": "Maliya Region", "subregions": {"maliya_main": {"name": "Maliya (Morbi district)", "lat": 23.0895, "lon": 70.7512}}},
    "south_gujarat": {"name": "South Gujarat", "subregions": {"surat": {"name": "Surat", "lat": 21.1702, "lon": 72.8311}, "dahej": {"name": "Dahej", "lat": 21.7000, "lon": 72.3820}}}
}

def get_wind_direction_name(degrees):
    if degrees is None: return "N/A"
    degrees = float(degrees) % 360
    directions = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
    return directions[int((degrees + 11.25) / 22.5) % 16]

def get_forecast(lat: float, lon: float):
    try:
        return openmeteo.weather_api("https://api.open-meteo.com/v1/forecast", params={"latitude": lat, "longitude": lon, "daily": ["weather_code", "temperature_2m_min", "temperature_2m_max", "precipitation_sum", "sunrise", "sunset"], "current": ["wind_speed_10m", "wind_direction_10m", "relative_humidity_2m"], "timezone": "auto"})[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def make_prediction(forecasts, humidity, wind_direction):
    if model:
        try:
            df = pd.DataFrame([{"Temp_Max": f['temp_max'], "Temp_Mean": (f['temp_max'] + f['temp_min']) / 2, "Temp_Min": f['temp_min'], "Humidity": humidity, "Wind_Max": 10.0, "Rain": f['precipitation']} for f in forecasts])
            features = {
                'temp_max_mean': float(df['Temp_Max'].mean()), 'temp_max_std': float(df['Temp_Max'].std() or 0.1),
                'temp_mean_mean': float(df['Temp_Mean'].mean()), 'temp_mean_std': float(df['Temp_Mean'].std() or 0.1),
                'temp_min_mean': float(df['Temp_Min'].mean()), 'temp_min_std': float(df['Temp_Min'].std() or 0.1),
                'humidity_mean': float(df['Humidity'].mean()), 'humidity_std': float(df['Humidity'].std() or 0.1), 'humidity_max': float(df['Humidity'].max()),
                'wind_max_mean': float(df['Wind_Max'].mean()), 'wind_max_std': float(df['Wind_Max'].std() or 0.1), 'wind_max_max': float(df['Wind_Max'].max()),
                'rain_total': float(df['Rain'].sum()), 'rain_mean': float(df['Rain'].mean()), 'rain_days': int((df['Rain'] > 0).sum()),
            }
            X_scaled = scaler.transform(pd.DataFrame([features])[feature_cols].fillna(0))
            pred, prob = model.predict(X_scaled)[0], model.predict_proba(X_scaled)[0]
            prediction = 'INCREASE' if pred == 1 else 'DECREASE'
            confidence = float(max(prob))
            return prediction, confidence, f"ML Prediction ({confidence*100:.0f}% confidence)"
        except Exception as e:
            print(f"ML error: {e}")
    
    # Fallback with wind direction
    avg_temp = sum(f['temp_max'] for f in forecasts) / len(forecasts)
    total_rain = sum(f['precipitation'] for f in forecasts)
    wind_dir_name = get_wind_direction_name(wind_direction)
    favorable_winds = ["N", "NW", "W", "SW"]
    is_favorable = wind_dir_name in favorable_winds
    
    score = (humidity < 65) + (total_rain < 1.5) + (avg_temp > 22) + is_favorable
    if score >= 3:
        return "INCREASE", min(0.65 + score*0.05, 0.85), f"Favorable: {avg_temp:.1f}°C, {humidity:.0f}% humidity, {wind_dir_name} wind, {total_rain:.1f}mm rain"
    else:
        return "DECREASE", min(0.55 + (4-score)*0.05, 0.80), f"Challenging: {avg_temp:.1f}°C, {humidity:.0f}% humidity, {wind_dir_name} wind, {total_rain:.1f}mm rain"

@app.get("/api/regions")
def get_regions():
    return {"regions": [{"key": k, "name": v["name"], "subregions": [{"key": sk, "name": sv["name"]} for sk, sv in v["subregions"].items()]} for k, v in REGIONS.items()]}

@app.get("/api/weather/{region}/{subregion}")
def get_weather(region: str, subregion: str):
    if region not in REGIONS or subregion not in REGIONS[region]["subregions"]:
        raise HTTPException(status_code=404)
    
    region_name, sub_data, sub_name = REGIONS[region]["name"], REGIONS[region]["subregions"][subregion], REGIONS[region]["subregions"][subregion]["name"]
    print(f"\n{region_name} > {sub_name}")
    
    try:
        response = get_forecast(sub_data["lat"], sub_data["lon"])
        current = response.Current()
        current_wind, current_wind_dir, current_humidity = current.Variables(0).Value(), current.Variables(1).Value(), current.Variables(2).Value()
        wind_dir_name = get_wind_direction_name(current_wind_dir)
        print(f"Wind {current_wind}km/h {wind_dir_name}({current_wind_dir}°), Humidity {current_humidity}%")
        
        daily = response.Daily()
        temps_min, temps_max, precips = daily.Variables(1).ValuesAsNumpy(), daily.Variables(2).ValuesAsNumpy(), daily.Variables(3).ValuesAsNumpy()
        dates = pd.date_range(start=pd.to_datetime(daily.Time(), unit="s", utc=True), end=pd.to_datetime(daily.TimeEnd(), unit="s", utc=True), freq=pd.Timedelta(seconds=daily.Interval()), inclusive="left")
        
        forecasts = [{"date": date.strftime('%Y-%m-%d'), "temp_max": float(temps_max[i]), "temp_min": float(temps_min[i]), "precipitation": float(precips[i])} for i, date in enumerate(dates[:7])]
        
        prediction, confidence, reasoning = make_prediction(forecasts, current_humidity, current_wind_dir)
        
        return {"region": region_name, "subregion": sub_name, "latitude": sub_data["lat"], "longitude": sub_data["lon"], "current_humidity": float(current_humidity), "current_wind": float(current_wind), "current_wind_direction": float(current_wind_dir), "current_wind_direction_name": wind_dir_name, "daily_forecasts": forecasts, "prediction": prediction, "confidence": confidence, "reasoning": reasoning}
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error: {e}")
        import traceback; traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return HTML

HTML = r"""<!DOCTYPE html><html><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width, initial-scale=1.0"/><title>SaltOS</title><script src="https://cdn.tailwindcss.com"></script><style>.mac-window { border: 1px solid #000; box-shadow: 2px 2px 0px #000; } .mac-button { border: 1px solid #000; box-shadow: 1px 1px 0px #000; } .mac-button:hover { background-color: #e0e0e0; } .increase { color: #0066cc; font-weight: bold; } .decrease { color: #cc0000; font-weight: bold; }</style></head><body class="bg-gray-300"><header class="fixed top-0 left-0 right-0 z-50 flex h-6 items-center border-b border-black bg-white px-4 text-xs font-bold"><span>SaltOS</span><span class="ml-auto" id="clock">10:00</span></header><main class="container mx-auto mt-12 px-6 pb-12 max-w-4xl"><h1 class="text-3xl font-black mb-2">Salt Production</h1><p class="text-sm mb-8">Weather forecast + Production prediction</p><div id="step1"><section class="mac-window bg-white"><div class="px-2 py-1 bg-gray-300 border-b border-black font-bold text-xs">Select Region</div><div id="regionList" class="p-4 space-y-3"></div></section></div><div id="step2" class="hidden"><section class="mac-window bg-white"><div class="px-2 py-1 bg-gray-300 border-b border-black font-bold text-xs">Weather + Prediction</div><div id="results" class="p-6"></div></section><button onclick="location.reload()" class="mac-button w-full bg-gray-300 py-2 px-4 text-xs font-bold mt-4">Back</button></div></main><script>async function loadRegions(){try{const r=await fetch('/api/regions');const data=await r.json();const list=document.getElementById('regionList');data.regions.forEach(region=>{const regionDiv=document.createElement('div');regionDiv.className='mac-window bg-gray-100';let html=`<div class="px-3 py-2 bg-gray-300 border-b border-black font-bold text-sm">${region.name}</div>`;html+='<div class="grid grid-cols-2 gap-2 p-3">';region.subregions.forEach(sub=>{html+=`<button onclick="getWeather('${region.key}','${sub.key}')" class="mac-button bg-white hover:bg-gray-200 py-2 px-3 text-xs font-bold">${sub.name}</button>`;});html+='</div>';regionDiv.innerHTML=html;list.appendChild(regionDiv);});}catch(e){document.getElementById('regionList').innerHTML=`<div class="p-4 bg-red-300">Error: ${e}</div>`;}}function getWeather(region,subregion){document.getElementById('step1').classList.add('hidden');document.getElementById('step2').classList.remove('hidden');const results=document.getElementById('results');results.innerHTML='<p style="text-align:center;font-weight:bold">Loading...</p>';fetch(`/api/weather/${region}/${subregion}`).then(r=>r.json()).then(data=>renderWeather(data)).catch(e=>{results.innerHTML=`<div class="p-4 bg-red-300">Error: ${e}</div>`});}function renderWeather(data){const results=document.getElementById('results');const predColor=data.prediction==='INCREASE'?'increase':'decrease';let html=`<div class="mac-window bg-white mb-4"><div class="px-3 py-2 bg-gray-300 border-b border-black font-bold">${data.region} - ${data.subregion}</div><div class="p-4"><table class="w-full text-sm mb-4"><tr class="border-b"><td class="py-2 font-bold">Latitude</td><td>${data.latitude.toFixed(3)}°</td></tr><tr class="border-b"><td class="py-2 font-bold">Longitude</td><td>${data.longitude.toFixed(3)}°</td></tr><tr class="border-b"><td class="py-2 font-bold">Humidity</td><td>${data.current_humidity.toFixed(1)}%</td></tr><tr class="border-b"><td class="py-2 font-bold">Wind Speed</td><td>${data.current_wind.toFixed(1)} km/h</td></tr><tr><td class="py-2 font-bold">Wind Direction</td><td>${data.current_wind_direction_name} (${data.current_wind_direction.toFixed(0)}°)</td></tr></table><div class="mac-window bg-yellow-100 p-3 mb-4"><div class="text-xs font-bold mb-2">PREDICTION</div><div class="${predColor}" style="font-size:1.5rem;margin-bottom:0.5rem">${data.prediction}</div><div class="text-xs mb-2">Confidence: ${(data.confidence*100).toFixed(0)}%</div><div class="text-xs">${data.reasoning}</div></div></div></div><div class="mac-window bg-white"><div class="px-3 py-2 bg-gray-300 border-b border-black font-bold text-sm">7-Day Forecast</div><div class="p-4"><table class="w-full text-xs border-collapse"><tr class="border-b bg-gray-100"><th class="px-2 py-2 text-left">Date</th><th class="px-2 py-2 text-right">Max</th><th class="px-2 py-2 text-right">Min</th><th class="px-2 py-2 text-right">Rain</th></tr>`;data.daily_forecasts.forEach(day=>{const d=new Date(day.date);const dayName=d.toLocaleDateString('en',{weekday:'short',month:'short',day:'numeric'});html+=`<tr class="border-b"><td class="px-2 py-2">${dayName}</td><td class="px-2 py-2 text-right font-bold">${day.temp_max.toFixed(1)}°C</td><td class="px-2 py-2 text-right">${day.temp_min.toFixed(1)}°C</td><td class="px-2 py-2 text-right">${day.precipitation.toFixed(1)}mm</td></tr>`;});html+='</table></div></div>';results.innerHTML=html;}function updateClock(){const now=new Date();document.getElementById('clock').textContent=now.toLocaleTimeString('en',{hour:'2-digit',minute:'2-digit'});}updateClock();setInterval(updateClock,1000);loadRegions();</script></body></html>"""

if __name__ == "__main__":
    import uvicorn
    print("\nSaltOS - Salt Production Weather\nhttp://localhost:8000\n")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)