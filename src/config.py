# src/config.py
DATA_PATH = "Data/salt_production_monthly_ml_ready.csv"
MODEL_PATH = "Models/random_forest.pkl"


RF_PARAMS = {
    "n_estimators": 300,
    "max_depth": 12,
    "random_state": 42,
    "n_jobs": -1
}
