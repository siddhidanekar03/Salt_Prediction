# ============================================================
# Logistic Regression + SHAP Analysis
# Salt Production (Weekly, Region-aware)
# ============================================================

import pandas as pd
import numpy as np
import shap
import matplotlib.pyplot as plt

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

# ============================================================
# 1. PATHS
# ============================================================

DATA_PATH = r"C:\Users\Utsav.Khairnar\proj\log_reg\region wise weather csv\output\salt_production_all_regions_weekly.csv"

OUTPUT_DIR = Path(r"C:\Users\Utsav.Khairnar\proj\log_reg\outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

# ============================================================
# 2. LOAD DATA
# ============================================================

df = pd.read_csv(DATA_PATH)

print("Dataset loaded:", df.shape)

# ============================================================
# 3. FEATURES & TARGET
# ============================================================

FEATURES = [
    'weekly_avg_temp_max',
    'weekly_avg_temp_mean',
    'weekly_avg_temp_min',
    'weekly_avg_humidity',
    'weekly_total_rainfall',
    'weekly_avg_wind_speed',
    'days_above_35C',
    'days_with_rain',
    'evaporation_potential_score',
    'production_favorability_index',
    'weather_stability_score',
    'is_production_season'
]

TARGET = 'weekly_production_above_average'

X = df[FEATURES]
y = df[TARGET]

# ============================================================
# 4. TRAIN / TEST SPLIT
# ============================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# ============================================================
# 5. FEATURE SCALING
# ============================================================

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# ============================================================
# 6. TRAIN LOGISTIC REGRESSION
# ============================================================

model = LogisticRegression(
    max_iter=1000,
    class_weight="balanced"
)

model.fit(X_train_scaled, y_train)

accuracy = model.score(X_test_scaled, y_test)
print(f"Model trained | Test accuracy: {accuracy:.3f}")

# ============================================================
# 7. COEFFICIENT PLOT (GLOBAL INSIGHT)
# ============================================================

coef_df = pd.DataFrame({
    "feature": FEATURES,
    "coefficient": model.coef_[0]
}).sort_values(by="coefficient")

plt.figure(figsize=(8, 6))
plt.barh(coef_df["feature"], coef_df["coefficient"])
plt.axvline(0, color="black", linewidth=0.8)
plt.title("Logistic Regression Coefficients\n(Impact on Production Increase)")
plt.xlabel("Coefficient (log-odds)")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "logistic_coefficients.png", dpi=300)
plt.close()

# ============================================================
# 8. SHAP SETUP
# ============================================================

# Model wrapper (SHAP needs raw features, model needs scaled)
def model_predict(X_raw):
    X_scaled = scaler.transform(X_raw)
    return model.predict_proba(X_scaled)[:, 1]

explainer = shap.Explainer(model_predict, X_train)
shap_values = explainer(X_test)

# ============================================================
# 9. SHAP SUMMARY (ALL DIMENSIONS)
# ============================================================

shap.summary_plot(shap_values, X_test, show=False)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "shap_summary.png", dpi=300)
plt.close()

# ============================================================
# 10. SHAP GLOBAL IMPORTANCE (BAR)
# ============================================================

shap.summary_plot(shap_values, X_test, plot_type="bar", show=False)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "shap_importance.png", dpi=300)
plt.close()

# ============================================================
# 11. SHAP DEPENDENCE PLOTS
# ============================================================

DEPENDENCE_FEATURES = [
    "weekly_avg_temp_mean",
    "weekly_avg_humidity",
    "weekly_total_rainfall"
]

for feature in DEPENDENCE_FEATURES:
    if feature not in FEATURES:
        continue

    shap.dependence_plot(
        feature,
        shap_values.values,
        X_test,
        show=False
    )
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / f"dependence_{feature}.png", dpi=300)
    plt.close()

# ============================================================
# 12. SHAP WATERFALL (SINGLE WEEK EXPLANATION)
# ============================================================

sample_idx = 0

shap.plots.waterfall(shap_values[sample_idx], show=False)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "shap_waterfall_sample.png", dpi=300)
plt.close()

# ============================================================
# 13. FINISHED
# ============================================================

print("\nAll outputs saved to:")
print(OUTPUT_DIR.resolve())
