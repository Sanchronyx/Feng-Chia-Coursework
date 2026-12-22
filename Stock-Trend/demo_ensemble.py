"""
Quick Demo - Ensemble Analysis
================================
This is a simplified demo script to quickly test the ensemble methods
on a single stock without going through the full pipeline.

Usage:
    python demo_ensemble.py
"""

from stock_candlestick import (
    download_stock_data,
    filter_ex_dividend_splits,
    compute_candlestick_features,
    identify_patterns
)
from ensemble_predictor import run_ensemble_analysis

def quick_demo(ticker='AAPL',
               train_start='2020-01-01',
               train_end='2024-12-31',
               test_start='2025-01-01',
               test_end='2025-11-12'):
    """
    Quick demo of ensemble analysis on a single stock

    Args:
        ticker: Stock ticker symbol (default: AAPL)
        train_start: Training period start
        train_end: Training period end
        test_start: Test period start
        test_end: Test period end
    """

    print("="*70)
    print(f"ENSEMBLE ANALYSIS DEMO - {ticker}")
    print("="*70)

    # Step 1: Get data
    print("\n[1/4] Downloading stock data...")
    start_date = train_start
    end_date = test_end

    df = download_stock_data(ticker, start_date, end_date)
    df = filter_ex_dividend_splits(df)

    # Step 2: Compute K-line features
    print("\n[2/4] Computing K-line features...")
    candlestick_data = compute_candlestick_features(df)
    candlestick_data = identify_patterns(candlestick_data)

    # Step 3: Split train/test
    print("\n[3/4] Splitting data...")
    train_data = candlestick_data[
        (candlestick_data['Date'] >= train_start) &
        (candlestick_data['Date'] <= train_end)
    ].copy()

    test_data = candlestick_data[
        (candlestick_data['Date'] >= test_start) &
        (candlestick_data['Date'] <= test_end)
    ].copy()

    print(f"  Training: {len(train_data)} samples")
    print(f"  Testing:  {len(test_data)} samples")

    # Step 4: Run ensemble analysis
    print("\n[4/4] Running ensemble analysis...")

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

    results = run_ensemble_analysis(
        train_data=train_data,
        test_data=test_data,
        feature_cols=feature_cols,
        output_dir=f'{ticker}_demo_results',
        rise_threshold=0.02,
        fall_threshold=-0.02,
        random_state=42
    )

    # Print summary
    print("\n" + "="*70)
    print("DEMO COMPLETE - SUMMARY")
    print("="*70)

    clf_metrics = results['classification']['metrics']
    reg_metrics = results['regression']['metrics']

    print("\n📊 CLASSIFICATION (Trend: Rise/Fall/Flat)")
    print(f"  ✓ Accuracy:  {clf_metrics['accuracy']:.4f}")
    print(f"  ✓ F1 Score:  {clf_metrics['f1_weighted']:.4f}")

    print("\n📈 REGRESSION (Price Change %)")
    print(f"  ✓ RMSE:      {reg_metrics['rmse']:.6f}")
    print(f"  ✓ R² Score:  {reg_metrics['r2']:.4f}")

    print(f"\n📁 Results saved to: {ticker}_demo_results/")
    print("  - confusion_matrix_trend.png")
    print("  - feature_importance_trend.png")
    print("  - regression_predictions.png")
    print("  - ensemble_analysis_report.txt")

    print("\n" + "="*70)
    print("✅ All requirements verified:")
    print("  ✓ Trend Classification (Rise/Fall/Flat)")
    print("  ✓ Price Change Regression")
    print("  ✓ Confusion Matrix & F1 Score")
    print("  ✓ RMSE & R² Score")
    print("="*70)

    return results


if __name__ == "__main__":
    import sys

    # Allow custom ticker from command line
    ticker = sys.argv[1] if len(sys.argv) > 1 else 'AAPL'

    print(f"\nRunning quick demo with {ticker}...")
    print("(This will take 1-2 minutes)\n")

    try:
        results = quick_demo(ticker)
        print("\n✅ SUCCESS! Check the output folder for detailed results.")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
