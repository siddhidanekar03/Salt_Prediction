# src/train.py

import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score

from preprocess import load_and_preprocess_data
from config import DATA_PATH, MODEL_PATH, RF_PARAMS

def train_model():
    X_train, X_test, y_train, y_test = load_and_preprocess_data(DATA_PATH)

    model = RandomForestRegressor(**RF_PARAMS)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)

    print("Random Forest MAE:", mean_absolute_error(y_test, preds))
    print("Random Forest R² :", r2_score(y_test, preds))

    joblib.dump(model, MODEL_PATH)
    print(f"Model saved to {MODEL_PATH}")

if __name__ == "__main__":
    train_model()
