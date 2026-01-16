import streamlit as st
import requests
import pandas as pd
import time

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Salt Production Dashboard", 
    page_icon="🏭",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stMetric { background-color: #ffffff; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    </style>
    """, unsafe_allow_html=True)

st.title("🏭 Salt Production Predictor")
st.markdown("Predict salt output based on weather conditions and historical trends.")
st.markdown("---")

# ---------- SIDEBAR INPUTS ----------
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # Weather inputs
    st.subheader("🌦️ Weather Forecast")
    col1, col2 = st.columns(2)
    with col1:
        rainfall = st.number_input("Rainfall (mm)", 0.0, 500.0, 5.0, help="Total expected monthly rainfall")
        temperature = st.number_input("Temp (°C)", 0.0, 60.0, 29.4)
    with col2:
        humidity = st.number_input("Humidity (%)", 0.0, 100.0, 58.5)
        wind_speed = st.number_input("Wind (km/h)", 0.0, 50.0, 12.0)
    
    st.markdown("---")
    
    # Time inputs
    st.subheader("📅 Timeframe")
    col1, col2 = st.columns(2)
    with col1:
        year = st.number_input("Year", 2000, 2030, 2026)
        month = st.number_input("Month", 1, 12, 1)
    with col2:
        quarter = (month - 1) // 3 + 1
        st.info(f"**Quarter:** {quarter}")
    
    st.markdown("---")
    
    # Historical production inputs
    st.subheader("📊 Historical Data")
    salt_lag_1 = st.number_input("Lag 1 (Tons)", 0.0, 20000.0, 4000.0)
    salt_lag_2 = st.number_input("Lag 2 (Tons)", 0.0, 20000.0, 3800.0)
    salt_lag_3 = st.number_input("Lag 3 (Tons)", 0.0, 20000.0, 3600.0)
    salt_lag_6 = st.number_input("Lag 6 (Tons)", 0.0, 20000.0, 3200.0)
    salt_roll_mean_3 = st.number_input("Roll Mean 3", 0.0, 20000.0, 3800.0)
    salt_roll_mean_6 = st.number_input("Roll Mean 6", 0.0, 20000.0, 3500.0)
    
    # PREDICT BUTTON
    predict_btn = st.button("🚀 Run AI Models", type="primary", use_container_width=True)
    
    if predict_btn:
        payload = {
            "rainfall": float(rainfall),
            "temperature": float(temperature),
            "humidity": float(humidity),
            "wind_speed": float(wind_speed),
            "year": int(year),
            "month": int(month),
            "salt_lag_1": float(salt_lag_1),
            "salt_lag_2": float(salt_lag_2),
            "salt_lag_3": float(salt_lag_3),
            "salt_lag_6": float(salt_lag_6),
            "salt_roll_mean_3": float(salt_roll_mean_3),
            "salt_roll_mean_6": float(salt_roll_mean_6),
        }
        st.session_state["payload"] = payload
        st.session_state["timestamp"] = time.time()

# ---------- MAIN DASHBOARD ----------
if "payload" in st.session_state:
    try:
        # Request to FastAPI (Running on Port 5000)
        with st.spinner("Analyzing data across all models..."):
            res = requests.post(
                "http://localhost:5000/predict_all", 
                json=st.session_state["payload"],
                timeout=10
            )
            res.raise_for_status()
            data = res.json()

        # Handle API errors
        if "error" in data:
            st.error(f"Prediction Error: {data['error']}")
        else:
            # 1. KPI CARDS
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("🎯 Average Prediction", f"{data.get('avg_prediction', 0):,.1f} Tons")
            with col2:
                risk = data.get("risk_level", "Unknown")
                st.metric("⚠️ Risk Level", risk)
            with col3:
                st.metric("🤖 Active Models", data.get("models_found", 0))

            st.markdown("---")

            # 2. CHARTS SECTION
            col_chart, col_table = st.columns([2, 1])
            
            preds = data.get("predictions", {})
            if preds:
                df_chart = pd.DataFrame(list(preds.items()), columns=["Model", "Prediction (Tons)"])
                
                with col_chart:
                    st.subheader("📈 Model Comparison")
                    st.bar_chart(df_chart.set_index("Model"), color="#2e7d32")
                
                with col_table:
                    st.subheader("📋 Detailed Output")
                    st.dataframe(df_chart, hide_index=True, use_container_width=True)
            
            st.markdown("---")

            # 3. INSIGHTS SECTION
            st.subheader("💡 Key Insights")
            c1, c2 = st.columns(2)
            with c1:
                if "High" in risk:
                    st.error(f"**Weather Warning:** {risk}. Salt evaporation slows down significantly with high moisture.")
                else:
                    st.success("**Optimal Conditions:** Low rainfall and current temperatures are ideal for salt crystallization.")
            with c2:
                st.info(f"**Data Freshness:** Results generated at {time.strftime('%H:%M:%S')}")

            with st.expander("🛠️ Debug: View Raw API Response"):
                st.json(data)

    except requests.exceptions.ConnectionError:
        st.error("❌ **Backend API not reachable.**")
        st.info("Make sure you have started your backend with: `uvicorn main:app --port 5000` in the terminal.")
    except Exception as e:
        st.error(f"An unexpected error occurred: {e}")
else:
    # Initial Welcome Screen
    st.info("👈 Please enter the weather and production parameters in the sidebar and click **'Run AI Models'** to see predictions.")
    
    # Add a helpful diagram of how salt evaporation works
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/d/d4/Salt_evaporation_ponds.jpg/1200px-Salt_evaporation_ponds.jpg", caption="Typical Salt Production Ponds")

# --- FOOTER ---
st.markdown("---")
st.caption("Salt Production Predictor v1.0 | Developed by Siddhi Danekar")