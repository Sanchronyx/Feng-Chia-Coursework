"""
Ensemble Method for Stock Trend Prediction
===========================================
This module extends the K-line pattern analysis from stock_candlestick.py
using ensemble learning methods for:
1. Trend Classification (Rise/Fall/Flat)
2. Price Change Regression
3. Cross-Stock Correlation Analysis
4. Performance Evaluation (Confusion Matrix, F1, RMSE, R²)

Author: Stock Trend Analysis Team
Date: 2025
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend to avoid tkinter errors
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, RandomForestRegressor, GradientBoostingRegressor
from sklearn.ensemble import VotingClassifier, VotingRegressor
from sklearn.linear_model import LogisticRegression, LinearRegression, Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    classification_report, confusion_matrix, f1_score, accuracy_score,
    mean_squared_error, r2_score, mean_absolute_error
)
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# PART 1: TREND CLASSIFICATION (Rise/Fall/Flat)
# ============================================================================

def create_trend_labels(data, rise_threshold=0.02, fall_threshold=-0.02):
    """
    Create trend labels from return_3d column

    Args:
        data: DataFrame with return_3d column
        rise_threshold: Threshold for classifying as 'Rise' (default: 2%)
        fall_threshold: Threshold for classifying as 'Fall' (default: -2%)

    Returns:
        DataFrame with trend_label column (1=Rise, 0=Flat, -1=Fall)
    """
    df = data.copy()

    def label_trend(return_3d):
        if pd.isna(return_3d):
            return np.nan
        if return_3d > rise_threshold:
            return 1   # Rise
        elif return_3d < fall_threshold:
            return -1  # Fall
        else:
            return 0   # Flat

    df['trend_label'] = df['return_3d'].apply(label_trend)

    # Statistics
    rise_count = (df['trend_label'] == 1).sum()
    flat_count = (df['trend_label'] == 0).sum()
    fall_count = (df['trend_label'] == -1).sum()
    total = rise_count + flat_count + fall_count

    print(f"\n  Trend Label Distribution:")
    print(f"    Rise (+):  {rise_count:4d} ({rise_count/total*100:5.1f}%)")
    print(f"    Flat (0):  {flat_count:4d} ({flat_count/total*100:5.1f}%)")
    print(f"    Fall (-):  {fall_count:4d} ({fall_count/total*100:5.1f}%)")

    return df


def build_ensemble_classifier(random_state=42):
    """
    Build an ensemble classifier using multiple models

    Returns:
        VotingClassifier with RandomForest, GradientBoosting, and LogisticRegression
    """
    # Individual models
    rf = RandomForestClassifier(
        n_estimators=200,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=random_state,
        n_jobs=-1
    )

    gb = GradientBoostingClassifier(
        n_estimators=200,
        max_depth=7,
        learning_rate=0.1,
        min_samples_split=5,
        random_state=random_state
    )

    lr = LogisticRegression(
        max_iter=1000,
        random_state=random_state,
        multi_class='multinomial'
    )

    # Ensemble voting classifier
    ensemble = VotingClassifier(
        estimators=[
            ('random_forest', rf),
            ('gradient_boosting', gb),
            ('logistic_regression', lr)
        ],
        voting='soft',  # Use probability-based voting
        n_jobs=-1
    )

    return ensemble, rf, gb, lr


def train_trend_classifier(train_data, feature_cols, random_state=42):
    """
    Train ensemble classifier for trend prediction

    Args:
        train_data: Training DataFrame with features and trend_label
        feature_cols: List of feature column names
        random_state: Random seed

    Returns:
        Trained ensemble model, scaler, and individual models
    """
    print("\n" + "="*70)
    print("TRAINING ENSEMBLE TREND CLASSIFIER")
    print("="*70)

    # Prepare data
    X_train = train_data[feature_cols].dropna()
    y_train = train_data.loc[X_train.index, 'trend_label']

    # Remove any NaN labels
    mask = ~y_train.isna()
    X_train = X_train[mask]
    y_train = y_train[mask]

    print(f"\n  Training samples: {len(X_train)}")
    print(f"  Features: {len(feature_cols)}")

    # Standardize features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)

    # Build and train ensemble
    ensemble, rf, gb, lr = build_ensemble_classifier(random_state)

    print("\n  Training ensemble models...")
    ensemble.fit(X_train_scaled, y_train)

    # Train individual models for feature importance
    rf.fit(X_train_scaled, y_train)

    # Training accuracy
    train_pred = ensemble.predict(X_train_scaled)
    train_acc = accuracy_score(y_train, train_pred)
    train_f1 = f1_score(y_train, train_pred, average='weighted')

    print(f"\n  Training Accuracy: {train_acc:.4f}")
    print(f"  Training F1 Score: {train_f1:.4f}")

    return ensemble, scaler, rf, X_train.columns


def evaluate_trend_classifier(model, scaler, test_data, feature_cols, output_dir=None):
    """
    Evaluate trend classifier on test data

    Args:
        model: Trained ensemble classifier
        scaler: Fitted StandardScaler
        test_data: Test DataFrame
        feature_cols: List of feature names
        output_dir: Directory to save confusion matrix plot

    Returns:
        Dictionary with evaluation metrics
    """
    print("\n" + "="*70)
    print("EVALUATING TREND CLASSIFIER ON TEST SET")
    print("="*70)

    # Prepare test data
    X_test = test_data[feature_cols].dropna()
    y_test = test_data.loc[X_test.index, 'trend_label']

    # Remove NaN labels
    mask = ~y_test.isna()
    X_test = X_test[mask]
    y_test = y_test[mask]

    print(f"\n  Test samples: {len(X_test)}")

    # Scale and predict
    X_test_scaled = scaler.transform(X_test)
    y_pred = model.predict(X_test_scaled)
    y_pred_proba = model.predict_proba(X_test_scaled)

    # Calculate metrics
    accuracy = accuracy_score(y_test, y_pred)
    f1_weighted = f1_score(y_test, y_pred, average='weighted')
    f1_macro = f1_score(y_test, y_pred, average='macro')

    print("\n" + "="*70)
    print("CLASSIFICATION METRICS")
    print("="*70)
    print(f"\n  Accuracy:        {accuracy:.4f}")
    print(f"  F1 Score (Weighted): {f1_weighted:.4f}")
    print(f"  F1 Score (Macro):    {f1_macro:.4f}")

    # Classification report
    print("\n" + "-"*70)
    print("DETAILED CLASSIFICATION REPORT")
    print("-"*70)
    target_names = ['Fall (-1)', 'Flat (0)', 'Rise (+1)']
    print(classification_report(y_test, y_pred, target_names=target_names))

    # Confusion matrix
    cm = confusion_matrix(y_test, y_pred)
    print("\n" + "-"*70)
    print("CONFUSION MATRIX")
    print("-"*70)
    print(f"{'':>12} {'Pred Fall':>12} {'Pred Flat':>12} {'Pred Rise':>12}")
    print(f"{'True Fall':<12} {cm[0][0]:>12} {cm[0][1]:>12} {cm[0][2]:>12}")
    print(f"{'True Flat':<12} {cm[1][0]:>12} {cm[1][1]:>12} {cm[1][2]:>12}")
    print(f"{'True Rise':<12} {cm[2][0]:>12} {cm[2][1]:>12} {cm[2][2]:>12}")

    # Plot confusion matrix
    if output_dir:
        plot_confusion_matrix(cm, target_names, output_dir)

    # Store predictions in test_data
    test_data_with_pred = test_data.copy()
    test_data_with_pred.loc[X_test.index, 'predicted_trend'] = y_pred
    test_data_with_pred.loc[X_test.index, 'pred_prob_fall'] = y_pred_proba[:, 0]
    test_data_with_pred.loc[X_test.index, 'pred_prob_flat'] = y_pred_proba[:, 1]
    test_data_with_pred.loc[X_test.index, 'pred_prob_rise'] = y_pred_proba[:, 2]

    return {
        'accuracy': accuracy,
        'f1_weighted': f1_weighted,
        'f1_macro': f1_macro,
        'confusion_matrix': cm,
        'y_test': y_test,
        'y_pred': y_pred,
        'y_pred_proba': y_pred_proba,
        'test_data_with_pred': test_data_with_pred
    }


def plot_confusion_matrix(cm, target_names, output_dir):
    """Plot and save confusion matrix heatmap"""
    import os

    plt.figure(figsize=(10, 8))

    # Normalize confusion matrix
    cm_normalized = cm.astype('float') / cm.sum(axis=1)[:, np.newaxis]

    # Create heatmap
    sns.heatmap(cm_normalized, annot=True, fmt='.2%', cmap='Blues',
                xticklabels=target_names, yticklabels=target_names,
                cbar_kws={'label': 'Percentage'})

    plt.title('Confusion Matrix - Trend Classification', fontsize=14, fontweight='bold')
    plt.ylabel('True Label', fontsize=12)
    plt.xlabel('Predicted Label', fontsize=12)

    # Add counts
    for i in range(len(target_names)):
        for j in range(len(target_names)):
            plt.text(j+0.5, i+0.7, f'n={cm[i,j]}',
                    ha='center', va='center', fontsize=9, color='gray')

    plt.tight_layout()
    output_file = os.path.join(output_dir, 'confusion_matrix_trend.png')
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"\n  Saved confusion matrix to: {output_file}")
    plt.close()


def plot_feature_importance(rf_model, feature_names, output_dir, top_n=15):
    """Plot feature importance from Random Forest model"""
    import os

    # Get feature importance
    importance_df = pd.DataFrame({
        'feature': feature_names,
        'importance': rf_model.feature_importances_
    }).sort_values('importance', ascending=False)

    print("\n" + "-"*70)
    print(f"TOP {top_n} MOST IMPORTANT FEATURES")
    print("-"*70)
    for i, row in importance_df.head(top_n).iterrows():
        print(f"  {row['feature']:<30} {row['importance']:.4f}")

    # Plot
    plt.figure(figsize=(12, 8))
    top_features = importance_df.head(top_n)
    plt.barh(range(len(top_features)), top_features['importance'])
    plt.yticks(range(len(top_features)), top_features['feature'])
    plt.xlabel('Importance Score', fontsize=12)
    plt.title(f'Top {top_n} Feature Importance (Random Forest)', fontsize=14, fontweight='bold')
    plt.gca().invert_yaxis()
    plt.grid(axis='x', alpha=0.3)
    plt.tight_layout()

    output_file = os.path.join(output_dir, 'feature_importance_trend.png')
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"\n  Saved feature importance plot to: {output_file}")
    plt.close()

    return importance_df


# ============================================================================
# PART 2: PRICE CHANGE REGRESSION
# ============================================================================

def build_ensemble_regressor(random_state=42):
    """
    Build an ensemble regressor for predicting price change percentage

    Returns:
        VotingRegressor with RandomForest, GradientBoosting, and Ridge
    """
    # Individual models
    rf = RandomForestRegressor(
        n_estimators=200,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=random_state,
        n_jobs=-1
    )

    gb = GradientBoostingRegressor(
        n_estimators=200,
        max_depth=7,
        learning_rate=0.1,
        min_samples_split=5,
        random_state=random_state
    )

    ridge = Ridge(alpha=1.0, random_state=random_state)

    # Ensemble voting regressor
    ensemble = VotingRegressor(
        estimators=[
            ('random_forest', rf),
            ('gradient_boosting', gb),
            ('ridge', ridge)
        ],
        n_jobs=-1
    )

    return ensemble, rf, gb, ridge


def train_price_regressor(train_data, feature_cols, random_state=42):
    """
    Train ensemble regressor for price change prediction

    Args:
        train_data: Training DataFrame with features and return_3d
        feature_cols: List of feature column names
        random_state: Random seed

    Returns:
        Trained ensemble model, scaler, and individual models
    """
    print("\n" + "="*70)
    print("TRAINING ENSEMBLE PRICE CHANGE REGRESSOR")
    print("="*70)

    # Prepare data
    X_train = train_data[feature_cols].dropna()
    y_train = train_data.loc[X_train.index, 'return_3d']

    # Remove any NaN labels
    mask = ~y_train.isna()
    X_train = X_train[mask]
    y_train = y_train[mask]

    print(f"\n  Training samples: {len(X_train)}")
    print(f"  Features: {len(feature_cols)}")
    print(f"  Target range: [{y_train.min():.4f}, {y_train.max():.4f}]")
    print(f"  Target mean: {y_train.mean():.4f}")
    print(f"  Target std: {y_train.std():.4f}")

    # Standardize features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)

    # Build and train ensemble
    ensemble, rf, gb, ridge = build_ensemble_regressor(random_state)

    print("\n  Training ensemble models...")
    ensemble.fit(X_train_scaled, y_train)

    # Train individual model for feature importance
    rf.fit(X_train_scaled, y_train)

    # Training metrics
    train_pred = ensemble.predict(X_train_scaled)
    train_rmse = np.sqrt(mean_squared_error(y_train, train_pred))
    train_r2 = r2_score(y_train, train_pred)
    train_mae = mean_absolute_error(y_train, train_pred)

    print(f"\n  Training RMSE: {train_rmse:.6f}")
    print(f"  Training R² Score: {train_r2:.4f}")
    print(f"  Training MAE: {train_mae:.6f}")

    return ensemble, scaler, rf, X_train.columns


def evaluate_price_regressor(model, scaler, test_data, feature_cols, output_dir=None):
    """
    Evaluate price regressor on test data

    Args:
        model: Trained ensemble regressor
        scaler: Fitted StandardScaler
        test_data: Test DataFrame
        feature_cols: List of feature names
        output_dir: Directory to save plots

    Returns:
        Dictionary with evaluation metrics
    """
    print("\n" + "="*70)
    print("EVALUATING PRICE REGRESSOR ON TEST SET")
    print("="*70)

    # Prepare test data
    X_test = test_data[feature_cols].dropna()
    y_test = test_data.loc[X_test.index, 'return_3d']

    # Remove NaN labels
    mask = ~y_test.isna()
    X_test = X_test[mask]
    y_test = y_test[mask]

    print(f"\n  Test samples: {len(X_test)}")

    # Scale and predict
    X_test_scaled = scaler.transform(X_test)
    y_pred = model.predict(X_test_scaled)

    # Calculate metrics
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    r2 = r2_score(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)

    print("\n" + "="*70)
    print("REGRESSION METRICS")
    print("="*70)
    print(f"\n  RMSE (Root Mean Squared Error): {rmse:.6f}")
    print(f"  R² Score:                        {r2:.4f}")
    print(f"  MAE (Mean Absolute Error):       {mae:.6f}")

    # Additional statistics
    print("\n" + "-"*70)
    print("PREDICTION STATISTICS")
    print("-"*70)
    print(f"  Actual Mean:     {y_test.mean():.6f}")
    print(f"  Predicted Mean:  {y_pred.mean():.6f}")
    print(f"  Actual Std:      {y_test.std():.6f}")
    print(f"  Predicted Std:   {y_pred.std():.6f}")

    # Plot predictions vs actual
    if output_dir:
        plot_regression_results(y_test, y_pred, output_dir)

    # Store predictions in test_data
    test_data_with_pred = test_data.copy()
    test_data_with_pred.loc[X_test.index, 'predicted_return'] = y_pred
    test_data_with_pred.loc[X_test.index, 'prediction_error'] = y_test - y_pred

    return {
        'rmse': rmse,
        'r2': r2,
        'mae': mae,
        'y_test': y_test,
        'y_pred': y_pred,
        'test_data_with_pred': test_data_with_pred
    }


def plot_regression_results(y_test, y_pred, output_dir):
    """Plot actual vs predicted prices"""
    import os

    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    # Scatter plot: Predicted vs Actual
    axes[0].scatter(y_test, y_pred, alpha=0.5, s=20)
    axes[0].plot([y_test.min(), y_test.max()],
                 [y_test.min(), y_test.max()],
                 'r--', lw=2, label='Perfect Prediction')
    axes[0].set_xlabel('Actual Return', fontsize=12)
    axes[0].set_ylabel('Predicted Return', fontsize=12)
    axes[0].set_title('Predicted vs Actual Returns', fontsize=14, fontweight='bold')
    axes[0].legend()
    axes[0].grid(alpha=0.3)

    # Residual plot
    residuals = y_test - y_pred
    axes[1].scatter(y_pred, residuals, alpha=0.5, s=20)
    axes[1].axhline(y=0, color='r', linestyle='--', lw=2)
    axes[1].set_xlabel('Predicted Return', fontsize=12)
    axes[1].set_ylabel('Residual (Actual - Predicted)', fontsize=12)
    axes[1].set_title('Residual Plot', fontsize=14, fontweight='bold')
    axes[1].grid(alpha=0.3)

    plt.tight_layout()
    output_file = os.path.join(output_dir, 'regression_predictions.png')
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"\n  Saved regression plot to: {output_file}")
    plt.close()


# ============================================================================
# PART 3: CROSS-STOCK CORRELATION ANALYSIS
# ============================================================================

def analyze_cross_stock_correlation(stock_data_dict, min_date=None, max_date=None):
    """
    Analyze correlation between different stocks' returns

    Args:
        stock_data_dict: Dictionary {ticker: DataFrame with Date and return_3d}
        min_date: Start date for analysis
        max_date: End date for analysis

    Returns:
        Correlation matrix and statistics
    """
    print("\n" + "="*70)
    print("CROSS-STOCK CORRELATION ANALYSIS")
    print("="*70)

    # Prepare return data for each stock
    return_dfs = []

    for ticker, data in stock_data_dict.items():
        df = data[['Date', 'return_3d']].copy()
        df = df.dropna(subset=['return_3d'])
        df = df.rename(columns={'return_3d': ticker})
        df = df.set_index('Date')
        return_dfs.append(df)

    # Merge all returns on common dates
    merged_returns = pd.concat(return_dfs, axis=1, join='inner')

    if min_date:
        merged_returns = merged_returns[merged_returns.index >= min_date]
    if max_date:
        merged_returns = merged_returns[merged_returns.index <= max_date]

    print(f"\n  Stocks analyzed: {len(stock_data_dict)}")
    print(f"  Common trading days: {len(merged_returns)}")
    print(f"  Date range: {merged_returns.index.min()} to {merged_returns.index.max()}")

    # Calculate correlation matrix
    correlation_matrix = merged_returns.corr()

    print("\n" + "-"*70)
    print("CORRELATION MATRIX (3-Day Returns)")
    print("-"*70)
    print(correlation_matrix.round(4))

    # Statistics
    # Get upper triangle of correlation matrix (excluding diagonal)
    mask = np.triu(np.ones_like(correlation_matrix, dtype=bool), k=1)
    correlations = correlation_matrix.where(mask).stack()

    print("\n" + "-"*70)
    print("CORRELATION STATISTICS")
    print("-"*70)
    print(f"  Average correlation:  {correlations.mean():.4f}")
    print(f"  Median correlation:   {correlations.median():.4f}")
    print(f"  Max correlation:      {correlations.max():.4f}")
    print(f"  Min correlation:      {correlations.min():.4f}")
    print(f"  Std correlation:      {correlations.std():.4f}")

    # Find most correlated pairs
    print("\n" + "-"*70)
    print("MOST CORRELATED STOCK PAIRS")
    print("-"*70)
    top_corr = correlations.nlargest(5)
    for (stock1, stock2), corr in top_corr.items():
        print(f"  {stock1} <-> {stock2}: {corr:.4f}")

    return {
        'correlation_matrix': correlation_matrix,
        'merged_returns': merged_returns,
        'correlations': correlations
    }


def plot_correlation_matrix(correlation_matrix, output_dir):
    """Plot correlation heatmap"""
    import os

    plt.figure(figsize=(12, 10))

    sns.heatmap(correlation_matrix, annot=True, fmt='.3f', cmap='coolwarm',
                center=0, vmin=-1, vmax=1, square=True, linewidths=1,
                cbar_kws={'label': 'Correlation Coefficient'})

    plt.title('Cross-Stock Return Correlation Matrix', fontsize=14, fontweight='bold')
    plt.tight_layout()

    output_file = os.path.join(output_dir, 'cross_stock_correlation.png')
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"\n  Saved correlation matrix to: {output_file}")
    plt.close()


def enhance_features_with_correlation(target_stock_data, reference_stock_data, reference_ticker):
    """
    Add correlated stock's features to enhance prediction

    Args:
        target_stock_data: DataFrame of target stock
        reference_stock_data: DataFrame of reference stock
        reference_ticker: Name of reference stock

    Returns:
        Enhanced DataFrame with correlation features
    """
    enhanced_data = target_stock_data.copy()

    # Merge on Date
    ref_features = reference_stock_data[['Date', 'return_3d', 'body_ratio', 'vol_ratio']].copy()
    ref_features = ref_features.rename(columns={
        'return_3d': f'{reference_ticker}_return',
        'body_ratio': f'{reference_ticker}_body',
        'vol_ratio': f'{reference_ticker}_vol'
    })

    enhanced_data = enhanced_data.merge(ref_features, on='Date', how='left')

    return enhanced_data


# ============================================================================
# MAIN EXECUTION FUNCTION
# ============================================================================

def run_ensemble_analysis(train_data, test_data, feature_cols, output_dir,
                         rise_threshold=0.02, fall_threshold=-0.02,
                         random_state=42):
    """
    Complete ensemble analysis pipeline

    Args:
        train_data: Training DataFrame from stock_candlestick.py
        test_data: Test DataFrame from stock_candlestick.py
        feature_cols: List of feature column names
        output_dir: Directory to save results
        rise_threshold: Threshold for Rise label
        fall_threshold: Threshold for Fall label
        random_state: Random seed

    Returns:
        Dictionary with all results
    """
    import os
    os.makedirs(output_dir, exist_ok=True)

    print("\n" + "="*70)
    print("ENSEMBLE METHOD - STOCK TREND PREDICTION")
    print("="*70)
    print(f"  Output directory: {output_dir}")
    print(f"  Training samples: {len(train_data)}")
    print(f"  Test samples: {len(test_data)}")
    print(f"  Features: {len(feature_cols)}")

    results = {}

    # ========== PART 1: CLASSIFICATION ==========
    print("\n" + "="*70)
    print("PART 1: TREND CLASSIFICATION (Rise/Fall/Flat)")
    print("="*70)

    # Create labels
    train_labeled = create_trend_labels(train_data, rise_threshold, fall_threshold)
    test_labeled = create_trend_labels(test_data, rise_threshold, fall_threshold)

    # Train classifier
    clf_model, clf_scaler, clf_rf, clf_features = train_trend_classifier(
        train_labeled, feature_cols, random_state
    )

    # Evaluate classifier
    clf_results = evaluate_trend_classifier(
        clf_model, clf_scaler, test_labeled, feature_cols, output_dir
    )

    # Feature importance
    clf_importance = plot_feature_importance(clf_rf, clf_features, output_dir, top_n=15)

    results['classification'] = {
        'model': clf_model,
        'scaler': clf_scaler,
        'metrics': clf_results,
        'feature_importance': clf_importance
    }

    # ========== PART 2: REGRESSION ==========
    print("\n" + "="*70)
    print("PART 2: PRICE CHANGE REGRESSION")
    print("="*70)

    # Train regressor
    reg_model, reg_scaler, reg_rf, reg_features = train_price_regressor(
        train_data, feature_cols, random_state
    )

    # Evaluate regressor
    reg_results = evaluate_price_regressor(
        reg_model, reg_scaler, test_data, feature_cols, output_dir
    )

    # Feature importance
    reg_importance = plot_feature_importance(reg_rf, reg_features, output_dir, top_n=15)

    results['regression'] = {
        'model': reg_model,
        'scaler': reg_scaler,
        'metrics': reg_results,
        'feature_importance': reg_importance
    }

    # Save summary report
    save_summary_report(results, output_dir)

    return results


def save_summary_report(results, output_dir):
    """Save text summary of all results"""
    import os

    report = f"""
{'='*70}
ENSEMBLE METHOD - STOCK TREND PREDICTION REPORT
{'='*70}

Generated: {pd.Timestamp.now()}
Output Directory: {output_dir}

{'='*70}
PART 1: TREND CLASSIFICATION RESULTS
{'='*70}

Accuracy:        {results['classification']['metrics']['accuracy']:.4f}
F1 Score (Weighted): {results['classification']['metrics']['f1_weighted']:.4f}
F1 Score (Macro):    {results['classification']['metrics']['f1_macro']:.4f}

Confusion Matrix:
{results['classification']['metrics']['confusion_matrix']}

Top 5 Important Features:
"""

    for i, row in results['classification']['feature_importance'].head(5).iterrows():
        report += f"  {row['feature']:<30} {row['importance']:.4f}\n"

    report += f"""

{'='*70}
PART 2: PRICE CHANGE REGRESSION RESULTS
{'='*70}

RMSE (Root Mean Squared Error): {results['regression']['metrics']['rmse']:.6f}
R² Score:                        {results['regression']['metrics']['r2']:.4f}
MAE (Mean Absolute Error):       {results['regression']['metrics']['mae']:.6f}

Top 5 Important Features:
"""

    for i, row in results['regression']['feature_importance'].head(5).iterrows():
        report += f"  {row['feature']:<30} {row['importance']:.4f}\n"

    report += f"""

{'='*70}
SUMMARY
{'='*70}

Classification Model: Successfully predicts trend direction (Rise/Fall/Flat)
Regression Model: Successfully predicts continuous price changes

Files Generated:
  - confusion_matrix_trend.png
  - feature_importance_trend.png
  - regression_predictions.png
  - ensemble_analysis_report.txt

{'='*70}
"""

    output_file = os.path.join(output_dir, 'ensemble_analysis_report.txt')
    with open(output_file, 'w') as f:
        f.write(report)

    print(f"\n  Saved summary report to: {output_file}")


if __name__ == "__main__":
    print("="*70)
    print("This module should be imported and used with stock_candlestick.py")
    print("="*70)
    print("\nExample usage:")
    print("""
    from stock_candlestick import *
    from ensemble_predictor import *

    # After running stock_candlestick.py analysis
    feature_cols = ['body_ratio', 'upper_shadow_ratio', 'lower_shadow_ratio',
                   'prev_body', 'prev_upper_shadow', 'prev_lower_shadow',
                   'gap', 'close_diff_prev_close', 'vol_ratio', 'trend5']

    results = run_ensemble_analysis(
        train_data=train_data,
        test_data=test_data,
        feature_cols=feature_cols,
        output_dir='ensemble_results'
    )
    """)
