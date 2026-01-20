"""
Logistic Regression Model with SHAP Analysis
=============================================
Explains model predictions using SHAP (SHapley Additive exPlanations)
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
    roc_auc_score, confusion_matrix, classification_report
)
import shap
import warnings
warnings.filterwarnings('ignore')

# ==============================================================================
# CONFIGURATION
# ==============================================================================
BASE_DIR = r"C:\Users\Utsav.Khairnar\proj\log_reg\region wise weather csv"
INPUT_FILE = f"{BASE_DIR}\\output\\salt_production_all_regions_weekly.csv"
OUTPUT_DIR = f"{BASE_DIR}\\output"
# ==============================================================================

def load_and_prepare_data():
    """Load data and prepare for modeling"""
    print("="*80)
    print("LOADING DATA")
    print("="*80)
    
    df = pd.read_csv(INPUT_FILE)
    print(f"✓ Loaded {len(df)} records")
    
    # Exclude non-feature columns
    exclude_cols = [
        'region', 'year', 'week', 'week_start_date', 'week_end_date',
        'season', 'annual_production', 'weekly_production_estimate',
        'monthly_weight', 'weekly_production_above_average', 'month'
    ]
    
    feature_cols = [col for col in df.columns if col not in exclude_cols]
    
    X = df[feature_cols]
    y = df['weekly_production_above_average']
    
    print(f"Features: {len(feature_cols)}")
    print(f"Target distribution: {y.value_counts().to_dict()}")
    
    return X, y, feature_cols, df

def train_model(X, y):
    """Train logistic regression model"""
    print("\n" + "="*80)
    print("TRAINING MODEL")
    print("="*80)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"Train: {len(X_train)} | Test: {len(X_test)}")
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = pd.DataFrame(
        scaler.fit_transform(X_train),
        columns=X_train.columns,
        index=X_train.index
    )
    X_test_scaled = pd.DataFrame(
        scaler.transform(X_test),
        columns=X_test.columns,
        index=X_test.index
    )
    
    # Train model
    model = LogisticRegression(
        penalty='l2',
        C=1.0,
        class_weight='balanced',
        solver='lbfgs',
        max_iter=1000,
        random_state=42
    )
    
    model.fit(X_train_scaled, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test_scaled)
    y_proba = model.predict_proba(X_test_scaled)[:, 1]
    
    print(f"✓ Model trained")
    print(f"\nTest Accuracy:  {accuracy_score(y_test, y_pred):.1%}")
    print(f"Test Precision: {precision_score(y_test, y_pred):.1%}")
    print(f"Test Recall:    {recall_score(y_test, y_pred):.1%}")
    print(f"Test ROC-AUC:   {roc_auc_score(y_test, y_proba):.3f}")
    
    return model, scaler, X_train_scaled, X_test_scaled, y_train, y_test

def create_shap_analysis(model, X_train, X_test, feature_names):
    """Create comprehensive SHAP analysis"""
    print("\n" + "="*80)
    print("SHAP ANALYSIS")
    print("="*80)
    
    print("Computing SHAP values...")
    
    # Create SHAP explainer
    # For logistic regression, we use LinearExplainer (faster)
    explainer = shap.LinearExplainer(model, X_train)
    
    # Calculate SHAP values for test set
    shap_values = explainer.shap_values(X_test)
    
    # Get expected value (baseline)
    expected_value = explainer.expected_value
    
    print(f"✓ SHAP values computed for {len(X_test)} test samples")
    
    return explainer, shap_values, expected_value

def create_shap_visualizations(shap_values, X_test, feature_names, expected_value):
    """Create all SHAP visualizations"""
    import os
    
    print("\n" + "="*80)
    print("CREATING SHAP VISUALIZATIONS")
    print("="*80)
    
    # 1. Summary Plot (Feature Importance)
    print("1. Summary plot (feature importance)...")
    plt.figure(figsize=(12, 8))
    shap.summary_plot(shap_values, X_test, plot_type="bar", show=False)
    plt.title("SHAP Feature Importance", fontsize=14, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}\\shap_feature_importance.png", dpi=300, bbox_inches='tight')
    plt.close()
    print(f"   ✓ Saved: shap_feature_importance.png")
    
    # 2. Summary Plot (Beeswarm)
    print("2. Summary plot (beeswarm - feature effects)...")
    plt.figure(figsize=(12, 10))
    shap.summary_plot(shap_values, X_test, show=False)
    plt.title("SHAP Feature Effects", fontsize=14, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}\\shap_summary_plot.png", dpi=300, bbox_inches='tight')
    plt.close()
    print(f"   ✓ Saved: shap_summary_plot.png")
    
    # 3. Waterfall Plot (Single Prediction Example)
    print("3. Waterfall plot (example prediction)...")
    fig, axes = plt.subplots(1, 2, figsize=(18, 8))
    
    # Example 1: High production prediction
    high_idx = np.argmax(np.sum(np.abs(shap_values), axis=1))
    plt.sca(axes[0])
    shap.waterfall_plot(
        shap.Explanation(
            values=shap_values[high_idx],
            base_values=expected_value,
            data=X_test.iloc[high_idx],
            feature_names=feature_names
        ),
        show=False
    )
    axes[0].set_title("High Production Week (Example)", fontsize=12, fontweight='bold')
    
    # Example 2: Low production prediction
    low_idx = np.argmin(np.sum(np.abs(shap_values), axis=1))
    plt.sca(axes[1])
    shap.waterfall_plot(
        shap.Explanation(
            values=shap_values[low_idx],
            base_values=expected_value,
            data=X_test.iloc[low_idx],
            feature_names=feature_names
        ),
        show=False
    )
    axes[1].set_title("Low Production Week (Example)", fontsize=12, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}\\shap_waterfall_examples.png", dpi=300, bbox_inches='tight')
    plt.close()
    print(f"   ✓ Saved: shap_waterfall_examples.png")
    
    # 4. Dependence Plots (Top 6 Features)
    print("4. Dependence plots (top 6 features)...")
    
    # Get top 6 features by mean absolute SHAP value
    mean_abs_shap = np.abs(shap_values).mean(axis=0)
    top_indices = np.argsort(mean_abs_shap)[-6:][::-1]
    top_features = [feature_names[i] for i in top_indices]
    
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    axes = axes.ravel()
    
    for idx, feature_idx in enumerate(top_indices):
        feature_name = feature_names[feature_idx]
        
        plt.sca(axes[idx])
        shap.dependence_plot(
            feature_idx,
            shap_values,
            X_test,
            show=False,
            ax=axes[idx]
        )
        axes[idx].set_title(f"SHAP: {feature_name}", fontsize=10, fontweight='bold')
    
    plt.suptitle("SHAP Dependence Plots - Top 6 Features", fontsize=14, fontweight='bold', y=1.00)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}\\shap_dependence_plots.png", dpi=300, bbox_inches='tight')
    plt.close()
    print(f"   ✓ Saved: shap_dependence_plots.png")
    
    # 5. Force Plot (for a few samples)
    print("5. Force plots (individual predictions)...")
    
    # Select 3 samples: low, medium, high production
    sorted_indices = np.argsort(shap_values)
    sample_indices = [
        sorted_indices[10],      # Low production
        sorted_indices[len(sorted_indices)//2],  # Medium
        sorted_indices[-10]      # High production
    ]
    
    fig, axes = plt.subplots(3, 1, figsize=(16, 12))
    
    for idx, sample_idx in enumerate(sample_indices):
        # Create force plot
        shap.force_plot(
            expected_value,
            shap_values[sample_idx],
            X_test.iloc[sample_idx],
            feature_names=feature_names,
            matplotlib=True,
            show=False,
            figsize=(16, 3)
        )
        
        # Get current figure and move it to subplot
        current_fig = plt.gcf()
        current_ax = current_fig.axes[0]
        
        # Copy to our figure
        for line in current_ax.get_lines():
            axes[idx].plot(line.get_xdata(), line.get_ydata())
        
        axes[idx].set_title(f"Sample {idx+1}: SHAP={shap_values[sample_idx]:.3f}", 
                           fontsize=10, fontweight='bold')
        
        plt.close(current_fig)
    
    plt.suptitle("SHAP Force Plots - Individual Predictions", fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}\\shap_force_plots.png", dpi=300, bbox_inches='tight')
    plt.close()
    print(f"   ✓ Saved: shap_force_plots.png")

def create_shap_summary_report(shap_values, X_test, feature_names):
    """Create a summary report of SHAP analysis"""
    print("\n" + "="*80)
    print("SHAP SUMMARY REPORT")
    print("="*80)
    
    # Calculate mean absolute SHAP values
    mean_abs_shap = np.abs(shap_values).mean(axis=0)
    
    # Create summary dataframe
    shap_summary = pd.DataFrame({
        'feature': feature_names,
        'mean_abs_shap': mean_abs_shap,
        'mean_shap': shap_values.mean(axis=0)
    }).sort_values('mean_abs_shap', ascending=False)
    
    print("\nTOP 15 FEATURES BY SHAP IMPORTANCE:")
    print("-" * 70)
    print(f"{'Feature':<35} {'Mean |SHAP|':<15} {'Mean SHAP':<15}")
    print("-" * 70)
    
    for _, row in shap_summary.head(15).iterrows():
        direction = "↑ Increases" if row['mean_shap'] > 0 else "↓ Decreases"
        print(f"{row['feature']:<35} {row['mean_abs_shap']:>10.4f}     {row['mean_shap']:>8.4f}  {direction}")
    
    # Save to CSV
    output_file = f"{OUTPUT_DIR}\\shap_feature_importance.csv"
    shap_summary.to_csv(output_file, index=False)
    print(f"\n✓ Full report saved to: shap_feature_importance.csv")
    
    return shap_summary

def create_comprehensive_comparison(model, shap_values, X_test, feature_names):
    """Compare SHAP importance with coefficient-based importance"""
    print("\n" + "="*80)
    print("SHAP vs COEFFICIENT COMPARISON")
    print("="*80)
    
    # SHAP importance
    mean_abs_shap = np.abs(shap_values).mean(axis=0)
    
    # Coefficient importance
    coefficients = np.abs(model.coef_[0])
    
    # Create comparison dataframe
    comparison = pd.DataFrame({
        'feature': feature_names,
        'shap_importance': mean_abs_shap / mean_abs_shap.max(),  # Normalize
        'coef_importance': coefficients / coefficients.max(),      # Normalize
    })
    
    # Plot comparison
    fig, axes = plt.subplots(1, 2, figsize=(16, 8))
    
    # Top 15 by SHAP
    top_shap = comparison.nlargest(15, 'shap_importance').sort_values('shap_importance')
    axes[0].barh(range(len(top_shap)), top_shap['shap_importance'], color='steelblue')
    axes[0].set_yticks(range(len(top_shap)))
    axes[0].set_yticklabels(top_shap['feature'], fontsize=9)
    axes[0].set_xlabel('Normalized SHAP Importance')
    axes[0].set_title('Top 15 Features by SHAP', fontsize=12, fontweight='bold')
    axes[0].grid(axis='x', alpha=0.3)
    
    # Top 15 by Coefficient
    top_coef = comparison.nlargest(15, 'coef_importance').sort_values('coef_importance')
    axes[1].barh(range(len(top_coef)), top_coef['coef_importance'], color='coral')
    axes[1].set_yticks(range(len(top_coef)))
    axes[1].set_yticklabels(top_coef['feature'], fontsize=9)
    axes[1].set_xlabel('Normalized Coefficient Importance')
    axes[1].set_title('Top 15 Features by Coefficient', fontsize=12, fontweight='bold')
    axes[1].grid(axis='x', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}\\shap_vs_coefficient_comparison.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ Saved: shap_vs_coefficient_comparison.png")
    
    # Correlation between SHAP and coefficient importance
    correlation = comparison['shap_importance'].corr(comparison['coef_importance'])
    print(f"\nCorrelation between SHAP and Coefficient importance: {correlation:.3f}")

def main():
    """Main execution"""
    import os
    
    print("\n" + "="*80)
    print("LOGISTIC REGRESSION WITH SHAP ANALYSIS")
    print("Salt Production Prediction")
    print("="*80)
    
    # Check if shap is installed
    try:
        import shap
    except ImportError:
        print("\n✗ ERROR: SHAP library not installed")
        print("\nPlease install it using:")
        print("  pip install shap")
        return
    
    # Create output directory
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
    
    try:
        # 1. Load data
        X, y, feature_names, df = load_and_prepare_data()
        
        # 2. Train model
        model, scaler, X_train, X_test, y_train, y_test = train_model(X, y)
        
        # 3. SHAP analysis
        explainer, shap_values, expected_value = create_shap_analysis(
            model, X_train, X_test, feature_names
        )
        
        # 4. Create visualizations
        create_shap_visualizations(shap_values, X_test, feature_names, expected_value)
        
        # 5. Summary report
        shap_summary = create_shap_summary_report(shap_values, X_test, feature_names)
        
        # 6. Comparison with coefficients
        create_comprehensive_comparison(model, shap_values, X_test, feature_names)
        
        # 7. Save model and scaler
        import joblib
        joblib.dump(model, f"{OUTPUT_DIR}\\model_with_shap.pkl")
        joblib.dump(scaler, f"{OUTPUT_DIR}\\scaler_with_shap.pkl")
        joblib.dump(explainer, f"{OUTPUT_DIR}\\shap_explainer.pkl")
        
        print("\n" + "="*80)
        print("COMPLETE!")
        print("="*80)
        print(f"\nAll results saved to: {OUTPUT_DIR}")
        print("\nGenerated files:")
        print("  1. shap_feature_importance.png      - Bar chart of feature importance")
        print("  2. shap_summary_plot.png            - Beeswarm plot showing effects")
        print("  3. shap_waterfall_examples.png      - Example predictions explained")
        print("  4. shap_dependence_plots.png        - Feature interaction plots")
        print("  5. shap_force_plots.png             - Individual prediction breakdown")
        print("  6. shap_vs_coefficient_comparison.png - SHAP vs coefficients")
        print("  7. shap_feature_importance.csv      - Detailed importance values")
        print("  8. model_with_shap.pkl              - Trained model")
        print("  9. shap_explainer.pkl               - SHAP explainer object")
        
        print("\n" + "="*80)
        print("INTERPRETATION GUIDE")
        print("="*80)
        print("""
SHAP values tell you:
  • HOW MUCH each feature contributes to a prediction
  • DIRECTION: Positive = increases production, Negative = decreases
  • MAGNITUDE: Larger |SHAP| = stronger effect
  
Key plots:
  • Feature Importance: Overall ranking of features
  • Summary Plot: Shows feature effects across all samples
  • Dependence Plots: How feature values relate to SHAP values
  • Waterfall Plots: Explains individual predictions step-by-step
        """)
        
        return model, scaler, explainer, shap_values, shap_summary
        
    except Exception as e:
        print(f"\n✗ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        raise

if __name__ == "__main__":
    model, scaler, explainer, shap_values, shap_summary = main()