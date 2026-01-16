import joblib
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score

from preprocess import load_and_preprocess_data
from config import DATA_PATH

def train_linear_regression():
    X_train, X_test, y_train, y_test = load_and_preprocess_data(DATA_PATH)

    model = Ridge(alpha=1.0)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)

    print("Linear (Ridge) MAE:", mean_absolute_error(y_test, preds))
    print("Linear (Ridge) R² :", r2_score(y_test, preds))

    joblib.dump(model, "Models/logistic_regression.pkl")
    print("Linear model saved to Models/logistic_regression.pkl")

if __name__ == "__main__":
    train_linear_regression()
