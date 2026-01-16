import joblib
from sklearn.metrics import mean_absolute_error, r2_score
from preprocess import load_and_preprocess_data
from config import DATA_PATH

# Load data
X_train, X_test, y_train, y_test = load_and_preprocess_data(DATA_PATH)

# Load all models
models = {
    "Random Forest": joblib.load("Models/random_forest.pkl"),
    "Linear (Ridge)": joblib.load("Models/logistic_regression.pkl"),
    "XGBoost": joblib.load("Models/xgboost.pkl")
}

# Compare models
print("Model Comparison:\n")
for name, model in models.items():
    preds = model.predict(X_test)
    mae = mean_absolute_error(y_test, preds)
    r2 = r2_score(y_test, preds)
    print(f"{name}: MAE = {mae:.4f}, R² = {r2:.4f}")
