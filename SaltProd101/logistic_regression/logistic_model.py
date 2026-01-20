"""
Logistic Regression Model for Salt Production Prediction
=========================================================
Option 2: Standard Train-Test Split (80-20)
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report,
    roc_curve, precision_recall_curve
)
import warnings
warnings.filterwarnings('ignore')

def load_and_prepare_data():
    """Load the engineered dataset and prepare for modeling"""
    print("="*80)
    print("LOADING DATA")
    print("="*80)
    
    # Load the daily weather + production direction dataset we created
    import os
    file_path = os.path.join(os.path.dirname(__file__), '..', 'dataset', 'daily_weather_prod_direction_all_regions.csv')
    if not os.path.exists(file_path):
        # Fallback to current directory if not found in dataset folder
        file_path = 'daily_weather_prod_direction_all_regions.csv'
        
    df = pd.read_csv(file_path)
    
    print(f"\nDataset shape: {df.shape}")
    print(f"Date range: {df['Year'].min()} to {df['Year'].max()}")
    print(f"Regions: {df['Region'].unique().tolist()}")
    
    # Define feature columns (exclude ID/meta and target columns)
    exclude_cols = [
        'Region', 'Year', 'time', 'Date',
        'Production', 'Prod_Prev_Year', 'Prod_Prev_Year_y',
        'Prod_Delta', 'Prod_Increase'
    ]
    
    feature_cols = [col for col in df.columns if col not in exclude_cols]
    
    print(f"\nNumber of features: {len(feature_cols)}")
    print(f"Feature columns: {feature_cols}")
    print(f"Target variable: Prod_Increase (1=increase vs previous year, 0=otherwise)")
    print(f"Target distribution:\n{df['Prod_Increase'].value_counts()}")
    print(f"Positive class ratio: {df['Prod_Increase'].mean():.2%}")
    
    # Prepare X and y
    X = df[feature_cols]
    y = df['Prod_Increase']
    
    return X, y, feature_cols, df

def split_data(X, y, test_size=0.2, random_state=42):
    """Split data into train and test sets"""
    print("\n" + "="*80)
    print("SPLITTING DATA")
    print("="*80)
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, 
        test_size=test_size, 
        random_state=random_state,
        stratify=y  # Maintains class distribution in both sets
    )
    
    print(f"\nTrain set size: {len(X_train)} ({len(X_train)/len(X)*100:.1f}%)")
    print(f"Test set size: {len(X_test)} ({len(X_test)/len(X)*100:.1f}%)")
    
    print(f"\nTrain target distribution:\n{y_train.value_counts()}")
    print(f"Test target distribution:\n{y_test.value_counts()}")
    
    return X_train, X_test, y_train, y_test

def scale_features(X_train, X_test):
    """Standardize features (important for logistic regression)"""
    print("\n" + "="*80)
    print("SCALING FEATURES")
    print("="*80)
    
    scaler = StandardScaler()
    
    # Fit on training data only
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Convert back to DataFrame to keep column names
    X_train_scaled = pd.DataFrame(X_train_scaled, columns=X_train.columns, index=X_train.index)
    X_test_scaled = pd.DataFrame(X_test_scaled, columns=X_test.columns, index=X_test.index)
    
    # Use plain ASCII to avoid Windows console encoding issues
    print("Features scaled using StandardScaler")
    print("  (Mean=0, Std=1)")
    
    return X_train_scaled, X_test_scaled, scaler

def train_model(X_train, y_train):
    """Train logistic regression model"""
    print("\n" + "="*80)
    print("TRAINING MODEL")
    print("="*80)
    
    # L2 regularized logistic regression with balanced class weights
    model = LogisticRegression(
        penalty='l2',           # Ridge regularization
        C=1.0,                  # Regularization strength (smaller = more regularization)
        class_weight='balanced',# Handles class imbalance
        solver='lbfgs',         # Optimization algorithm
        max_iter=1000,          # Maximum iterations
        random_state=42
    )
    
    print("\nModel Configuration:")
    print(f"  Penalty: L2 (Ridge)")
    print(f"  Regularization (C): 1.0")
    print(f"  Class weights: Balanced")
    print(f"  Solver: lbfgs")
    
    # Train
    model.fit(X_train, y_train)
    
    # Use plain ASCII to avoid Windows console encoding issues
    print("\nModel trained successfully!")
    
    return model

def evaluate_model(model, X_train, X_test, y_train, y_test, feature_cols):
    """Comprehensive model evaluation"""
    print("\n" + "="*80)
    print("MODEL EVALUATION")
    print("="*80)
    
    # Predictions
    y_train_pred = model.predict(X_train)
    y_test_pred = model.predict(X_test)
    
    # Prediction probabilities (for ROC-AUC)
    y_train_proba = model.predict_proba(X_train)[:, 1]
    y_test_proba = model.predict_proba(X_test)[:, 1]
    
    # Calculate metrics
    metrics = {
        'Set': ['Training', 'Test'],
        'Accuracy': [
            accuracy_score(y_train, y_train_pred),
            accuracy_score(y_test, y_test_pred)
        ],
        'Precision': [
            precision_score(y_train, y_train_pred),
            precision_score(y_test, y_test_pred)
        ],
        'Recall': [
            recall_score(y_train, y_train_pred),
            recall_score(y_test, y_test_pred)
        ],
        'F1-Score': [
            f1_score(y_train, y_train_pred),
            f1_score(y_test, y_test_pred)
        ],
        'ROC-AUC': [
            roc_auc_score(y_train, y_train_proba),
            roc_auc_score(y_test, y_test_proba)
        ]
    }
    
    metrics_df = pd.DataFrame(metrics)
    
    print("\n1. PERFORMANCE METRICS:")
    print("-" * 60)
    print(metrics_df.to_string(index=False))
    
    # Classification report for test set
    print("\n2. DETAILED CLASSIFICATION REPORT (Test Set):")
    print("-" * 60)
    print(classification_report(y_test, y_test_pred, 
                                target_names=['Decreased (0)', 'Increased (1)']))
    
    # Confusion matrix
    print("\n3. CONFUSION MATRIX (Test Set):")
    print("-" * 60)
    cm = confusion_matrix(y_test, y_test_pred)
    print(f"                  Predicted")
    print(f"                  0 (Dec)  1 (Inc)")
    print(f"Actual  0 (Dec)     {cm[0,0]:3d}     {cm[0,1]:3d}")
    print(f"        1 (Inc)     {cm[1,0]:3d}     {cm[1,1]:3d}")
    
    # Business metrics
    tn, fp, fn, tp = cm.ravel()
    print("\n4. BUSINESS METRICS:")
    print("-" * 60)
    print(f"True Negatives (Correct 'Decrease'):  {tn}")
    print(f"False Positives (Wrong 'Increase'):   {fp}")
    print(f"False Negatives (Missed 'Increase'):  {fn}")
    print(f"True Positives (Correct 'Increase'):  {tp}")
    print(f"\nFalse Positive Rate: {fp/(fp+tn):.2%} (Predicted increase but decreased)")
    print(f"False Negative Rate: {fn/(fn+tp):.2%} (Predicted decrease but increased)")
    
    # Feature importance (coefficients)
    print("\n5. TOP 10 MOST IMPORTANT FEATURES:")
    print("-" * 60)
    
    feature_importance = pd.DataFrame({
        'feature': feature_cols,
        'coefficient': model.coef_[0],
        'abs_coefficient': np.abs(model.coef_[0])
    }).sort_values('abs_coefficient', ascending=False)
    
    print(feature_importance[['feature', 'coefficient']].head(10).to_string(index=False))
    print("\nPositive coefficient = increases probability of production increase")
    print("Negative coefficient = decreases probability of production increase")
    
    return metrics_df, cm, feature_importance, y_test_pred, y_test_proba

def create_visualizations(model, X_test, y_test, y_test_pred, y_test_proba, 
                         cm, feature_importance, metrics_df):
    """Create comprehensive visualizations"""
    print("\n" + "="*80)
    print("CREATING VISUALIZATIONS")
    print("="*80)
    
    fig = plt.figure(figsize=(18, 12))
    
    # 1. Confusion Matrix Heatmap
    ax1 = plt.subplot(2, 3, 1)
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar=False, ax=ax1)
    ax1.set_title('Confusion Matrix', fontsize=14, fontweight='bold')
    ax1.set_ylabel('Actual')
    ax1.set_xlabel('Predicted')
    ax1.set_xticklabels(['Decreased', 'Increased'])
    ax1.set_yticklabels(['Decreased', 'Increased'])
    
    # 2. ROC Curve
    ax2 = plt.subplot(2, 3, 2)
    fpr, tpr, _ = roc_curve(y_test, y_test_proba)
    roc_auc = roc_auc_score(y_test, y_test_proba)
    ax2.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (AUC = {roc_auc:.3f})')
    ax2.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', label='Random')
    ax2.set_xlim([0.0, 1.0])
    ax2.set_ylim([0.0, 1.05])
    ax2.set_xlabel('False Positive Rate')
    ax2.set_ylabel('True Positive Rate')
    ax2.set_title('ROC Curve', fontsize=14, fontweight='bold')
    ax2.legend(loc="lower right")
    ax2.grid(alpha=0.3)
    
    # 3. Precision-Recall Curve
    ax3 = plt.subplot(2, 3, 3)
    precision, recall, _ = precision_recall_curve(y_test, y_test_proba)
    ax3.plot(recall, precision, color='blue', lw=2)
    ax3.set_xlabel('Recall')
    ax3.set_ylabel('Precision')
    ax3.set_title('Precision-Recall Curve', fontsize=14, fontweight='bold')
    ax3.grid(alpha=0.3)
    
    # 4. Feature Importance (Top 15)
    ax4 = plt.subplot(2, 3, 4)
    top_features = feature_importance.head(15)
    colors = ['green' if x > 0 else 'red' for x in top_features['coefficient']]
    ax4.barh(range(len(top_features)), top_features['coefficient'], color=colors)
    ax4.set_yticks(range(len(top_features)))
    ax4.set_yticklabels(top_features['feature'], fontsize=8)
    ax4.set_xlabel('Coefficient Value')
    ax4.set_title('Top 15 Feature Coefficients', fontsize=14, fontweight='bold')
    ax4.axvline(x=0, color='black', linestyle='-', linewidth=0.5)
    ax4.grid(alpha=0.3, axis='x')
    
    # 5. Performance Metrics Comparison
    ax5 = plt.subplot(2, 3, 5)
    metrics_plot = metrics_df.set_index('Set')[['Accuracy', 'Precision', 'Recall', 'F1-Score', 'ROC-AUC']]
    metrics_plot.T.plot(kind='bar', ax=ax5, color=['#3498db', '#e74c3c'])
    ax5.set_title('Train vs Test Performance', fontsize=14, fontweight='bold')
    ax5.set_ylabel('Score')
    ax5.set_ylim([0, 1.0])
    ax5.legend(loc='lower right')
    ax5.grid(alpha=0.3, axis='y')
    plt.setp(ax5.xaxis.get_majorticklabels(), rotation=45, ha='right')
    
    # 6. Prediction Distribution
    ax6 = plt.subplot(2, 3, 6)
    ax6.hist(y_test_proba[y_test == 0], bins=20, alpha=0.5, label='Actual: Decreased', color='red')
    ax6.hist(y_test_proba[y_test == 1], bins=20, alpha=0.5, label='Actual: Increased', color='green')
    ax6.set_xlabel('Predicted Probability')
    ax6.set_ylabel('Frequency')
    ax6.set_title('Prediction Probability Distribution', fontsize=14, fontweight='bold')
    ax6.legend()
    ax6.axvline(x=0.5, color='black', linestyle='--', linewidth=2, label='Decision Threshold')
    ax6.grid(alpha=0.3)
    
    plt.tight_layout()
    # Ensure output directory exists
    import os
    if not os.path.exists('log_reg'):
        os.makedirs('log_reg')
    # Save plots locally in the log_reg directory
    plt.savefig('log_reg/model_evaluation.png', dpi=300, bbox_inches='tight')
    print("Visualizations saved to: log_reg/model_evaluation.png")

def save_results(metrics_df, feature_importance, model, scaler):
    """Save model results and artifacts"""
    print("\n" + "="*80)
    print("SAVING RESULTS")
    print("="*80)
    
    # Ensure output directory exists
    import os
    if not os.path.exists('log_reg'):
        os.makedirs('log_reg')
    
    # Save metrics
    metrics_df.to_csv('log_reg/model_metrics.csv', index=False)
    print("Metrics saved to: log_reg/model_metrics.csv")
    
    # Save feature importance
    feature_importance.to_csv('log_reg/feature_importance.csv', index=False)
    print("Feature importance saved to: log_reg/feature_importance.csv")
    
    # Save model using joblib (more efficient for sklearn models)
    import joblib
    joblib.dump(model, 'log_reg/logistic_regression_model.pkl')
    joblib.dump(scaler, 'log_reg/scaler.pkl')
    print("Model saved to: log_reg/logistic_regression_model.pkl")
    print("Scaler saved to: log_reg/scaler.pkl")

def main():
    """Main execution function"""
    print("\n" + "="*80)
    print("SALT PRODUCTION PREDICTION - LOGISTIC REGRESSION MODEL")
    print("Option 2: Standard Train-Test Split")
    print("="*80)
    
    # Step 1: Load data
    X, y, feature_cols, df = load_and_prepare_data()
    
    # Step 2: Split data (80-20)
    X_train, X_test, y_train, y_test = split_data(X, y, test_size=0.2, random_state=42)
    
    # Step 3: Scale features
    X_train_scaled, X_test_scaled, scaler = scale_features(X_train, X_test)
    
    # Step 4: Train model
    model = train_model(X_train_scaled, y_train)
    
    # Step 5: Evaluate model
    metrics_df, cm, feature_importance, y_test_pred, y_test_proba = evaluate_model(
        model, X_train_scaled, X_test_scaled, y_train, y_test, feature_cols
    )
    
    # Step 6: Create visualizations
    create_visualizations(
        model, X_test_scaled, y_test, y_test_pred, y_test_proba,
        cm, feature_importance, metrics_df
    )
    
    # Step 7: Save results
    save_results(metrics_df, feature_importance, model, scaler)
    
    print("\n" + "="*80)
    print("MODEL TRAINING COMPLETE!")
    print("="*80)
    print("\nNext steps:")
    print("1. Review the metrics and visualizations")
    print("2. Check feature importance to understand what drives predictions")
    print("3. Use the saved model to make predictions on new data")
    print("4. Consider Option 3 (Time Series CV) for more robust evaluation")
    
    return model, scaler, metrics_df, feature_importance

if __name__ == "__main__":
    model, scaler, metrics_df, feature_importance = main()