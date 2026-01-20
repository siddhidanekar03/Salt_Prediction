import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.preprocessing import LabelEncoder
import matplotlib.pyplot as plt
import seaborn as sns

# Load the data
df = pd.read_csv('merged_weather_production_all_regions.csv')

print("=" * 100)
print("RANDOM FOREST MODEL FOR SALT PRODUCTION PREDICTION")
print("=" * 100)
print(f"\nDataset shape: {df.shape}")
print(f"\nFirst few rows:")
print(df.head())

# Prepare features and target
# Features: Weather variables + Region (encoded)
# Target: Production

# Encode Region as numeric
le = LabelEncoder()
df['Region_Encoded'] = le.fit_transform(df['Region'])

# Feature columns (excluding Year, Production, and original Region)
feature_cols = [
    'Wind_Speed_Avg',
    'Humidity_Avg',
    'Precipitation_Sum',
    'Temp_Max_Avg',
    'Temp_Mean_Avg',
    'Temp_Min_Avg',
    'Wind_Direction_Avg',
    'Region_Encoded'
]

X = df[feature_cols]
y = df['Production']

print(f"\nFeatures: {feature_cols}")
print(f"Target: Production")
print(f"\nFeature statistics:")
print(X.describe())
print(f"\nTarget statistics:")
print(y.describe())

# Split the data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=df['Region']
)

print(f"\nTrain set: {X_train.shape[0]} samples")
print(f"Test set: {X_test.shape[0]} samples")

# Train Random Forest model
print("\n" + "=" * 100)
print("TRAINING RANDOM FOREST MODEL")
print("=" * 100)

rf_model = RandomForestRegressor(
    n_estimators=100,
    max_depth=10,
    min_samples_split=5,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1
)

rf_model.fit(X_train, y_train)

# Make predictions
y_train_pred = rf_model.predict(X_train)
y_test_pred = rf_model.predict(X_test)

# Evaluate model
train_mse = mean_squared_error(y_train, y_train_pred)
test_mse = mean_squared_error(y_test, y_test_pred)
train_rmse = np.sqrt(train_mse)
test_rmse = np.sqrt(test_mse)
train_mae = mean_absolute_error(y_train, y_train_pred)
test_mae = mean_absolute_error(y_test, y_test_pred)
train_r2 = r2_score(y_train, y_train_pred)
test_r2 = r2_score(y_test, y_test_pred)

print("\nModel Performance:")
print("-" * 100)
print(f"Training Set:")
print(f"  RMSE: {train_rmse:.4f}")
print(f"  MAE:  {train_mae:.4f}")
print(f"  R²:   {train_r2:.4f}")
print(f"\nTest Set:")
print(f"  RMSE: {test_rmse:.4f}")
print(f"  MAE:  {test_mae:.4f}")
print(f"  R²:   {test_r2:.4f}")

# Feature importance
print("\n" + "=" * 100)
print("FEATURE IMPORTANCE")
print("=" * 100)

feature_importance = pd.DataFrame({
    'Feature': feature_cols,
    'Importance': rf_model.feature_importances_
}).sort_values('Importance', ascending=False)

print("\nFeature Importance (sorted):")
print(feature_importance.to_string(index=False))

# Create visualization of feature importance
plt.figure(figsize=(10, 6))
sns.barplot(data=feature_importance, x='Importance', y='Feature', hue='Feature', palette='viridis', legend=False)
plt.title('Random Forest Feature Importance', fontsize=14, fontweight='bold')
plt.xlabel('Importance', fontsize=12)
plt.ylabel('Feature', fontsize=12)
plt.tight_layout()
plt.savefig('feature_importance.png', dpi=300, bbox_inches='tight')
print("\nFeature importance plot saved as 'feature_importance.png'")

# Actual vs Predicted plot
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Training set
axes[0].scatter(y_train, y_train_pred, alpha=0.6)
axes[0].plot([y_train.min(), y_train.max()], [y_train.min(), y_train.max()], 'r--', lw=2)
axes[0].set_xlabel('Actual Production', fontsize=12)
axes[0].set_ylabel('Predicted Production', fontsize=12)
axes[0].set_title(f'Training Set (R² = {train_r2:.4f})', fontsize=12, fontweight='bold')
axes[0].grid(True, alpha=0.3)

# Test set
axes[1].scatter(y_test, y_test_pred, alpha=0.6, color='orange')
axes[1].plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
axes[1].set_xlabel('Actual Production', fontsize=12)
axes[1].set_ylabel('Predicted Production', fontsize=12)
axes[1].set_title(f'Test Set (R² = {test_r2:.4f})', fontsize=12, fontweight='bold')
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('predictions_vs_actual.png', dpi=300, bbox_inches='tight')
print("Predictions vs Actual plot saved as 'predictions_vs_actual.png'")

# Predictions by region
print("\n" + "=" * 100)
print("PREDICTIONS BY REGION (Test Set)")
print("=" * 100)

test_results = pd.DataFrame({
    'Region': df.loc[X_test.index, 'Region'].values,
    'Actual': y_test.values,
    'Predicted': y_test_pred,
    'Error': y_test.values - y_test_pred,
    'Abs_Error': np.abs(y_test.values - y_test_pred)
})

region_stats = test_results.groupby('Region').agg({
    'Actual': 'mean',
    'Predicted': 'mean',
    'Abs_Error': 'mean'
}).round(2)

region_stats.columns = ['Avg_Actual', 'Avg_Predicted', 'Avg_Abs_Error']
print("\n" + region_stats.to_string())

# Save predictions
test_results.to_csv('rf_predictions.csv', index=False)
print("\nTest set predictions saved to 'rf_predictions.csv'")

# Model summary
print("\n" + "=" * 100)
print("MODEL SUMMARY")
print("=" * 100)
print(f"\nModel Type: Random Forest Regressor")
print(f"Number of Trees: {rf_model.n_estimators}")
print(f"Max Depth: {rf_model.max_depth}")
print(f"Min Samples Split: {rf_model.min_samples_split}")
print(f"Min Samples Leaf: {rf_model.min_samples_leaf}")
print(f"\nOverall Test Performance:")
print(f"  RMSE: {test_rmse:.2f} Lac MT")
print(f"  MAE:  {test_mae:.2f} Lac MT")
print(f"  R²:   {test_r2:.4f}")

# Show some example predictions
print("\n" + "=" * 100)
print("SAMPLE PREDICTIONS (Test Set)")
print("=" * 100)
print(test_results.head(10).to_string(index=False))

print("\n" + "=" * 100)
print("Analysis complete!")
print("=" * 100)

