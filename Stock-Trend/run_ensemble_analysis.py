"""
Integration Script: Ensemble Analysis with K-Line Patterns
===========================================================
This script integrates stock_candlestick.py with ensemble_predictor.py
to perform comprehensive stock trend prediction analysis.

Usage:
    python run_ensemble_analysis.py
"""

import os
import sys
import pandas as pd
import numpy as np
from stock_candlestick import (
    download_stock_data,
    filter_ex_dividend_splits,
    compute_candlestick_features,
    identify_patterns
)
from ensemble_predictor import (
    run_ensemble_analysis,
    analyze_cross_stock_correlation,
    plot_correlation_matrix,
    enhance_features_with_correlation,
    create_trend_labels,
    build_ensemble_classifier,
    train_trend_classifier,
    evaluate_trend_classifier,
    plot_feature_importance,
    train_price_regressor,
    evaluate_price_regressor
)


def analyze_single_stock_with_ensemble(ticker, start_date, end_date,
                                       train_start, train_end,
                                       test_start, test_end,
                                       output_dir):
    """
    Analyze a single stock with K-line patterns + Ensemble methods

    Args:
        ticker: Stock ticker symbol
        start_date, end_date: Overall date range
        train_start, train_end: Training period
        test_start, test_end: Test period
        output_dir: Output directory

    Returns:
        Dictionary with analysis results
    """
    print(f"\n{'='*70}")
    print(f"ANALYZING {ticker} WITH ENSEMBLE METHODS")
    print(f"{'='*70}")

    os.makedirs(output_dir, exist_ok=True)

    # Step 1: Download and prepare data (from stock_candlestick.py)
    print("\n" + "="*70)
    print("STEP 1: Data Preparation")
    print("="*70)

    df = download_stock_data(ticker, start_date, end_date)
    df = filter_ex_dividend_splits(df)
    candlestick_data = compute_candlestick_features(df)
    candlestick_data = identify_patterns(candlestick_data)

    # Split train/test
    train_data = candlestick_data[
        (candlestick_data['Date'] >= train_start) &
        (candlestick_data['Date'] <= train_end)
    ].copy()

    test_data = candlestick_data[
        (candlestick_data['Date'] >= test_start) &
        (candlestick_data['Date'] <= test_end)
    ].copy()

    print(f"\n  Training: {len(train_data)} samples ({train_start} to {train_end})")
    print(f"  Testing:  {len(test_data)} samples ({test_start} to {test_end})")

    # Step 2: Define features (10 features from K-line analysis)
    feature_cols = [
        'body_ratio',
        'upper_shadow_ratio',
        'lower_shadow_ratio',
        'prev_body',
        'prev_upper_shadow',
        'prev_lower_shadow',
        'gap',
        'close_diff_prev_close',
        'vol_ratio',
        'trend5'
    ]

    # Step 3: Run ensemble analysis
    print("\n" + "="*70)
    print("STEP 2: Ensemble Learning Analysis")
    print("="*70)

    results = run_ensemble_analysis(
        train_data=train_data,
        test_data=test_data,
        feature_cols=feature_cols,
        output_dir=output_dir,
        rise_threshold=0.02,   # 2% for rise
        fall_threshold=-0.02,  # -2% for fall
        random_state=42
    )

    # Step 4: Save processed data
    print("\n" + "="*70)
    print("STEP 3: Saving Results")
    print("="*70)

    # Save predictions
    clf_test_data = results['classification']['metrics']['test_data_with_pred']
    reg_test_data = results['regression']['metrics']['test_data_with_pred']

    clf_test_data.to_csv(os.path.join(output_dir, f'{ticker}_classification_results.csv'), index=False)
    reg_test_data.to_csv(os.path.join(output_dir, f'{ticker}_regression_results.csv'), index=False)

    print(f"\n  [OK] Saved classification results")
    print(f"  [OK] Saved regression results")

    # Return for cross-stock analysis
    return {
        'ticker': ticker,
        'train_data': train_data,
        'test_data': test_data,
        'full_data': candlestick_data,
        'results': results,
        'output_dir': output_dir
    }


def analyze_multiple_stocks_with_correlation(tickers, start_date, end_date,
                                             train_start, train_end,
                                             test_start, test_end,
                                             base_output_dir='ensemble_analysis'):
    """
    Analyze multiple stocks and perform cross-stock correlation analysis

    Args:
        tickers: List of stock tickers
        start_date, end_date: Overall date range
        train_start, train_end: Training period
        test_start, test_end: Test period
        base_output_dir: Base directory for outputs

    Returns:
        Dictionary with all stock results
    """
    print("\n" + "="*70)
    print(f"MULTI-STOCK ENSEMBLE ANALYSIS ({len(tickers)} stocks)")
    print("="*70)

    all_results = {}

    # Analyze each stock
    for ticker in tickers:
        output_dir = os.path.join(base_output_dir, f'{ticker}_ensemble')
        try:
            result = analyze_single_stock_with_ensemble(
                ticker, start_date, end_date,
                train_start, train_end,
                test_start, test_end,
                output_dir
            )
            all_results[ticker] = result
        except Exception as e:
            print(f"\n[X] ERROR analyzing {ticker}: {e}")
            import traceback
            traceback.print_exc()
            continue

    # Cross-stock correlation analysis
    if len(all_results) > 1:
        print("\n" + "="*70)
        print("STEP 4: CROSS-STOCK CORRELATION ANALYSIS")
        print("="*70)

        # Prepare data dict for correlation
        stock_data_dict = {
            ticker: result['full_data']
            for ticker, result in all_results.items()
        }

        corr_results = analyze_cross_stock_correlation(
            stock_data_dict,
            min_date=train_start,
            max_date=train_end
        )

        # Save correlation matrix
        corr_output_dir = os.path.join(base_output_dir, 'correlation_analysis')
        os.makedirs(corr_output_dir, exist_ok=True)

        plot_correlation_matrix(corr_results['correlation_matrix'], corr_output_dir)

        corr_results['correlation_matrix'].to_csv(
            os.path.join(corr_output_dir, 'correlation_matrix.csv')
        )

        # Enhanced prediction using correlation
        print("\n" + "="*70)
        print("STEP 5: ENHANCED PREDICTION WITH CORRELATION")
        print("="*70)

        # Find most correlated pairs
        corr_matrix = corr_results['correlation_matrix']
        tickers_list = list(all_results.keys())

        for i, target_ticker in enumerate(tickers_list):
            # Find most correlated stock
            correlations = corr_matrix[target_ticker].drop(target_ticker)
            if len(correlations) > 0:
                best_ref_ticker = correlations.idxmax()
                best_corr = correlations.max()

                print(f"\n  {target_ticker}: Best correlation with {best_ref_ticker} (r={best_corr:.4f})")

                # Enhance features
                target_data = all_results[target_ticker]['full_data']
                ref_data = all_results[best_ref_ticker]['full_data']

                enhanced_train = enhance_features_with_correlation(
                    all_results[target_ticker]['train_data'],
                    all_results[best_ref_ticker]['train_data'],
                    best_ref_ticker
                )

                enhanced_test = enhance_features_with_correlation(
                    all_results[target_ticker]['test_data'],
                    all_results[best_ref_ticker]['test_data'],
                    best_ref_ticker
                )

                # Enhanced features
                enhanced_feature_cols = [
                    'body_ratio', 'upper_shadow_ratio', 'lower_shadow_ratio',
                    'prev_body', 'prev_upper_shadow', 'prev_lower_shadow',
                    'gap', 'close_diff_prev_close', 'vol_ratio', 'trend5',
                    f'{best_ref_ticker}_return',
                    f'{best_ref_ticker}_body',
                    f'{best_ref_ticker}_vol'
                ]

                # Run enhanced analysis
                enhanced_output_dir = os.path.join(
                    base_output_dir,
                    f'{target_ticker}_enhanced_with_{best_ref_ticker}'
                )

                print(f"  Running enhanced prediction for {target_ticker}...")

                try:
                    enhanced_results = run_ensemble_analysis(
                        train_data=enhanced_train,
                        test_data=enhanced_test,
                        feature_cols=enhanced_feature_cols,
                        output_dir=enhanced_output_dir,
                        rise_threshold=0.02,
                        fall_threshold=-0.02,
                        random_state=42
                    )

                    all_results[target_ticker]['enhanced_results'] = enhanced_results

                    print(f"  [OK] Enhanced analysis complete")
                    print(f"       Original Accuracy: {all_results[target_ticker]['results']['classification']['metrics']['accuracy']:.4f}")
                    print(f"       Enhanced Accuracy: {enhanced_results['classification']['metrics']['accuracy']:.4f}")
                    print(f"       Original R²:       {all_results[target_ticker]['results']['regression']['metrics']['r2']:.4f}")
                    print(f"       Enhanced R²:       {enhanced_results['regression']['metrics']['r2']:.4f}")

                except Exception as e:
                    print(f"  [X] Enhanced analysis failed: {e}")

    # Print final summary
    print("\n" + "="*70)
    print("FINAL SUMMARY - ALL STOCKS")
    print("="*70)

    summary_data = []
    for ticker, result in all_results.items():
        clf_metrics = result['results']['classification']['metrics']
        reg_metrics = result['results']['regression']['metrics']

        summary_data.append({
            'Ticker': ticker,
            'Accuracy': clf_metrics['accuracy'],
            'F1 Score': clf_metrics['f1_weighted'],
            'RMSE': reg_metrics['rmse'],
            'R² Score': reg_metrics['r2']
        })

    summary_df = pd.DataFrame(summary_data)
    print("\n", summary_df.to_string(index=False))

    # Save summary
    summary_df.to_csv(os.path.join(base_output_dir, 'all_stocks_summary.csv'), index=False)

    print("\n" + "="*70)
    print("ANALYSIS COMPLETE")
    print("="*70)
    print(f"\n  Results saved to: {base_output_dir}")

    return all_results


# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    print("="*70)
    print("STOCK ENSEMBLE PREDICTION SYSTEM")
    print("="*70)

    # Get user input
    num_stocks = int(input("\nHow many stocks do you want to analyze? ").strip())

    tickers = []
    for i in range(num_stocks):
        ticker = input(f"Enter stock ticker #{i+1} (e.g., AAPL, MSFT): ").strip().upper()
        if ticker:
            tickers.append(ticker)

    if len(tickers) == 0:
        print("\n[X] No valid tickers entered. Exiting.")
        sys.exit(1)

    # Get date ranges
    print("\n" + "="*70)
    print("DATE RANGES")
    print("="*70)
    start_date = input("Overall start date (YYYY-MM-DD) [2016-01-01]: ").strip() or "2016-01-01"
    end_date = input("Overall end date (YYYY-MM-DD) [2025-12-31]: ").strip() or "2025-12-31"
    train_start = input("Training start (YYYY-MM-DD) [2016-01-01]: ").strip() or "2016-01-01"
    train_end = input("Training end (YYYY-MM-DD) [2024-12-31]: ").strip() or "2024-12-31"
    test_start = input("Testing start (YYYY-MM-DD) [2025-01-01]: ").strip() or "2025-01-01"
    test_end = input("Testing end (YYYY-MM-DD) [2025-12-31]: ").strip() or "2025-12-31"

    # Run analysis
    results = analyze_multiple_stocks_with_correlation(
        tickers=tickers,
        start_date=start_date,
        end_date=end_date,
        train_start=train_start,
        train_end=train_end,
        test_start=test_start,
        test_end=test_end,
        base_output_dir='ensemble_analysis'
    )

    print("\n" + "="*70)
    print("ALL DONE!")
    print("="*70)
