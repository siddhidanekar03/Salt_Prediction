import joblib
import matplotlib.pyplot as plt
import pandas as pd
from preprocess import load_and_preprocess_data
from config import DATA_PATH

# Load data
X_train, X_test, y_train, y_test = load_and_preprocess_data(DATA_PATH)
feature_names = X_train.columns

# Load models
rf_model = joblib.load("Models/random_forest.pkl")
xgb_model = joblib.load("Models/xgboost.pkl")

def plot_feature_importance(model, feature_names, model_name):
    importances = model.feature_importances_
    fi_df = pd.DataFrame({
        "Feature": feature_names,
        "Importance": importances
    }).sort_values(by="Importance", ascending=False)
    
    print(f"\nTop features for {model_name}:\n")
    print(fi_df.head(10))
    
    # Plot
    plt.figure(figsize=(10,6))
    plt.barh(fi_df['Feature'], fi_df['Importance'])
    plt.gca().invert_yaxis()
    plt.title(f"{model_name} Feature Importance")
    plt.show()

# Plot for Random Forest
plot_feature_importance(rf_model, feature_names, "Random Forest")

# Plot for XGBoost
plot_feature_importance(xgb_model, feature_names, "XGBoost")
