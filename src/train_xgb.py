import joblib
import xgboost as xgb
from sklearn.metrics import mean_absolute_error, r2_score

from preprocess import load_and_preprocess_data
from config import DATA_PATH

def train_xgb():
    # Load preprocessed data
    X_train, X_test, y_train, y_test = load_and_preprocess_data(DATA_PATH)

   
    model = xgb.XGBRegressor(
        n_estimators=300,
        max_depth=6,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42
    )

    # Train the model
    model.fit(X_train, y_train)

    # Predictions
    preds = model.predict(X_test)

    # Evaluation
    print("XGBoost MAE:", mean_absolute_error(y_test, preds))
    print("XGBoost R² :", r2_score(y_test, preds))

    # Save the model
    joblib.dump(model, "Models/xgboost.pkl")
    print("XGBoost model saved to Models/xgboost.pkl")

if __name__ == "__main__":
    train_xgb()
