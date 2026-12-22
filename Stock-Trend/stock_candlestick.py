import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from sklearn.preprocessing import StandardScaler
from sklearn.metrics.pairwise import euclidean_distances, cosine_similarity
import os

def download_stock_data(ticker, start_date, end_date, max_retries=3):
    """
    Step 1: Download stock data using yfinance
    Returns OHLCV (Open, High, Low, Close, Volume) data
    """
    print(f"Downloading {ticker} data from {start_date} to {end_date}...")

    for attempt in range(max_retries):
        try:
            stock = yf.Ticker(ticker)
            df = stock.history(start=start_date, end=end_date, auto_adjust=False)

            if df.empty:
                raise ValueError(f"No data available for {ticker}. Possible reasons:\n"
                               f"  - Ticker symbol may be incorrect\n"
                               f"  - Stock may be delisted or suspended\n"
                               f"  - Date range may be invalid\n"
                               f"  - Check ticker on https://finance.yahoo.com")

            df.reset_index(inplace=True)
            print(f"[OK] Downloaded {len(df)} trading days of data")
            return df

        except Exception as e:
            if attempt < max_retries - 1:
                import time
                wait_time = 2 ** attempt  # Exponential backoff: 1s, 2s, 4s
                print(f"  Attempt {attempt + 1} failed: {str(e)}")
                print(f"  Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                # Final attempt failed
                raise ValueError(f"Failed to download {ticker} after {max_retries} attempts.\n"
                               f"Error: {str(e)}\n"
                               f"Possible solutions:\n"
                               f"  1. Check your internet connection\n"
                               f"  2. Verify ticker symbol is correct (try https://finance.yahoo.com)\n"
                               f"  3. Stock may be delisted - try a different ticker\n"
                               f"  4. Try again later (Yahoo Finance may be experiencing issues)")

def filter_ex_dividend_splits(df, threshold=0.3):
    """
    Remove invalid patterns caused by ex-dividends or stock splits.
    Detects abnormal price gaps between consecutive days.
    """
    df = df.copy()
    df['price_gap'] = abs((df['Open'] - df['Close'].shift(1)) / df['Close'].shift(1))
    df['valid'] = df['price_gap'] < threshold
    valid_df = df[df['valid']].drop(columns=['price_gap', 'valid']).reset_index(drop=True)

    removed_count = len(df) - len(valid_df)
    if removed_count > 0:
        print(f"  Filtered out {removed_count} days with ex-dividend/split adjustments")

    return valid_df

def compute_candlestick_features(df):
    """
    Step 2: Convert OHLCV data into candlestick pattern features

    Candlestick components:
    - Body: difference between open and close
    - Upper shadow: distance from top of body to high
    - Lower shadow: distance from bottom of body to low
    """
    data = df.copy()

    # Calculate candlestick components (absolute values)
    data['body'] = data['Close'] - data['Open']
    data['body_abs'] = abs(data['body'])
    data['upper_shadow'] = data['High'] - data[['Open', 'Close']].max(axis=1)
    data['lower_shadow'] = data[['Open', 'Close']].min(axis=1) - data['Low']

    # Normalized features following academic paper (Image 3):
    # 上影線: (H-max(O,C))/C *100
    # 下影線: (min(O,C)-L)/C *100
    # 實體線: (C-O)/C *100

    # Avoid division by zero for very small close prices
    data['close_safe'] = data['Close'].replace(0, np.nan)

    data['upper_shadow_ratio'] = data['upper_shadow'] / data['close_safe']
    data['lower_shadow_ratio'] = data['lower_shadow'] / data['close_safe']
    data['body_ratio'] = data['body'] / data['close_safe']  # Note: using signed body, not abs

    # Also keep price range for reference
    data['price_range'] = data['High'] - data['Low']

    # Candlestick type
    data['is_bullish'] = data['Close'] > data['Open']
    data['is_bearish'] = data['Close'] < data['Open']
    data['is_doji'] = data['body_abs'] < (data['price_range'] * 0.1)

    # Previous day features (normalized by previous day's close)
    prev_close = data['Close'].shift(1).replace(0, np.nan)

    data['prev_body'] = data['body'].shift(1) / prev_close
    data['prev_upper_shadow'] = data['upper_shadow'].shift(1) / prev_close
    data['prev_lower_shadow'] = data['lower_shadow'].shift(1) / prev_close
    data['prev_close'] = prev_close  # Keep for reference

    # Gap features (as per Image 3)
    # 開盤型態: (O-CT-1)/C *100
    # 收盤型態: (C-CT-1)/C *100
    data['gap'] = (data['Open'] - data['Close'].shift(1)) / data['close_safe']
    data['close_diff_prev_close'] = (data['Close'] - data['Close'].shift(1)) / data['close_safe']

    # Volume ratio: (V - 5MV) / V
    data['vol_5ma'] = data['Volume'].rolling(window=5).mean()
    data['vol_ratio'] = (data['Volume'] - data['vol_5ma']) / data['Volume']

    # 前五日趨勢 (Image 3): (7日前的收盤價-2天前的收盤價)/7天前的收盤價
    # Note: This appears to be (Close_T-7 - Close_T-2) / Close_T-7
    data['close_t_minus_2'] = data['Close'].shift(2)
    data['close_t_minus_7'] = data['Close'].shift(7)
    data['trend5'] = (data['close_t_minus_7'] - data['close_t_minus_2']) / data['close_t_minus_7']

    # Calculate 3-day future return (for pattern prediction)
    data['close_future_3d'] = data['Close'].shift(-3)
    data['return_3d'] = (data['close_future_3d'] - data['Close']) / data['Close']

    # Label large rises and falls (>5% or <-5%)
    data['large_rise'] = data['return_3d'] > 0.05
    data['large_fall'] = data['return_3d'] < -0.05

    return data

def identify_patterns(data):
    """
    Step 3: Identify common candlestick patterns
    """
    patterns = data.copy()

    # Hammer: small body at top, long lower shadow
    patterns['hammer'] = (
        (patterns['body_ratio'] < 0.3) &
        (patterns['lower_shadow_ratio'] > 0.6) &
        (patterns['upper_shadow_ratio'] < 0.2)
    )

    # Shooting Star: small body at bottom, long upper shadow
    patterns['shooting_star'] = (
        (patterns['body_ratio'] < 0.3) &
        (patterns['upper_shadow_ratio'] > 0.6) &
        (patterns['lower_shadow_ratio'] < 0.2)
    )

    # Doji: very small body
    patterns['doji'] = patterns['is_doji']

    # Bullish Engulfing
    patterns['bullish_engulfing'] = (
        patterns['is_bullish'] &
        (patterns['prev_body'] < 0) &
        (patterns['body_abs'] > abs(patterns['prev_body']))
    )

    # Bearish Engulfing
    patterns['bearish_engulfing'] = (
        patterns['is_bearish'] &
        (patterns['prev_body'] > 0) &
        (patterns['body_abs'] > patterns['prev_body'])
    )

    return patterns

def visualize_candlesticks(data, start_idx=0, num_candles=20, title="Candlestick Chart"):
    """
    Step 4: Visualize candlesticks
    """
    subset = data.iloc[start_idx:start_idx + num_candles]

    fig, ax = plt.subplots(figsize=(14, 6))

    for i, (idx, row) in enumerate(subset.iterrows()):
        color = 'green' if row['Close'] >= row['Open'] else 'red'

        # Draw high-low line (shadow)
        ax.plot([i, i], [row['Low'], row['High']], color=color, linewidth=1)

        # Draw open-close box (body)
        height = abs(row['Close'] - row['Open'])
        bottom = min(row['Close'], row['Open'])
        rect = Rectangle((i - 0.3, bottom), 0.6, height,
                        facecolor=color, edgecolor=color)
        ax.add_patch(rect)

    ax.set_xlim(-0.5, num_candles - 0.5)
    ax.set_xlabel('Trading Day')
    ax.set_ylabel('Price ($)')
    ax.set_title(title)
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    return fig

def visualize_single_pattern(data, pattern_idx, context_days=2, title="K-Line Pattern"):
    """
    Visualize a single K-line pattern with context days before and after.
    """
    # Get pattern and surrounding days
    start_idx = max(0, pattern_idx - context_days)
    end_idx = min(len(data), pattern_idx + context_days + 1)
    subset = data.iloc[start_idx:end_idx]

    if len(subset) == 0:
        return None

    fig, ax = plt.subplots(figsize=(4, 3))

    for i, (idx, row) in enumerate(subset.iterrows()):
        # Highlight the main pattern day
        if idx == pattern_idx:
            color = 'blue' if row['Close'] >= row['Open'] else 'orange'
            linewidth = 2
        else:
            color = 'green' if row['Close'] >= row['Open'] else 'red'
            linewidth = 1

        # Draw high-low line (shadow)
        ax.plot([i, i], [row['Low'], row['High']], color=color, linewidth=linewidth)

        # Draw open-close box (body)
        height = abs(row['Close'] - row['Open'])
        bottom = min(row['Close'], row['Open'])
        rect = Rectangle((i - 0.3, bottom), 0.6, height,
                        facecolor=color, edgecolor=color, linewidth=linewidth)
        ax.add_patch(rect)

    ax.set_xlim(-0.5, len(subset) - 0.5)
    ax.set_xticks([])
    ax.set_ylabel('Price', fontsize=8)
    ax.set_title(title, fontsize=9)
    ax.grid(True, alpha=0.2)

    return fig

def create_top_patterns_gui(top_patterns_df, pattern_type, full_data, ticker):
    """
    Create a GUI visualization showing top 10 patterns in a grid layout.
    """
    if len(top_patterns_df) == 0:
        print(f"  No {pattern_type} patterns to visualize")
        return None

    num_patterns = min(10, len(top_patterns_df))
    rows = 2
    cols = 5

    fig, axes = plt.subplots(rows, cols, figsize=(20, 8))
    fig.suptitle(f'Top {num_patterns} {pattern_type.upper()} K-Line Patterns for {ticker}\n(Sorted by Profitability)',
                 fontsize=16, fontweight='bold')

    # Flatten axes for easier iteration
    axes_flat = axes.flatten()

    for idx, (_, pattern) in enumerate(top_patterns_df.head(10).iterrows()):
        ax = axes_flat[idx]

        # Get the pattern prototype index
        proto_idx = pattern['prototype_idx']

        # Find the pattern in full data
        try:
            pattern_row = full_data.loc[proto_idx]
            context_start = max(0, proto_idx - 2)
            context_end = min(len(full_data), proto_idx + 3)
            subset = full_data.iloc[context_start:context_end]

            # Calculate the offset for the main pattern
            main_pattern_offset = proto_idx - context_start

            # Draw candlesticks
            for i, (p_idx, row) in enumerate(subset.iterrows()):
                # Highlight the main pattern day
                if i == main_pattern_offset:
                    color = 'blue' if row['Close'] >= row['Open'] else 'orange'
                    linewidth = 2
                else:
                    color = 'green' if row['Close'] >= row['Open'] else 'red'
                    linewidth = 1

                # Draw high-low line
                ax.plot([i, i], [row['Low'], row['High']], color=color, linewidth=linewidth)

                # Draw open-close box
                height = abs(row['Close'] - row['Open'])
                bottom = min(row['Close'], row['Open'])
                rect = Rectangle((i - 0.3, bottom), 0.6, height,
                                facecolor=color, edgecolor=color, linewidth=linewidth)
                ax.add_patch(rect)

            # Format the subplot
            pattern_date = str(pattern['prototype_date'])[:10] if pd.notna(pattern['prototype_date']) else 'N/A'
            title = (f"#{idx+1} | {pattern_date}\n"
                    f"Ret: {pattern['avg_return']:.2%} | Acc: {pattern['accuracy']:.1%}\n"
                    f"Freq: {pattern['frequency']} | Prof: {pattern['profitability']:.4f}")

            ax.set_title(title, fontsize=8)
            ax.set_xlim(-0.5, len(subset) - 0.5)
            ax.set_xticks([])
            ax.set_yticks([])
            ax.grid(True, alpha=0.2)

        except Exception as e:
            ax.text(0.5, 0.5, f'Pattern #{idx+1}\nError loading',
                   ha='center', va='center', transform=ax.transAxes)
            ax.set_xticks([])
            ax.set_yticks([])

    # Hide unused subplots
    for idx in range(num_patterns, len(axes_flat)):
        axes_flat[idx].axis('off')

    plt.tight_layout()
    return fig

def calculate_pattern_similarity(pattern1, pattern2, method='euclidean', feature_cols=None):
    """
    Calculate similarity between two K-line patterns using various methods.

    Methods:
    - 'euclidean': Euclidean distance (lower = more similar)
    - 'cosine': Cosine similarity (higher = more similar, range 0-1)
    - 'dtw': Dynamic Time Warping distance (for sequence comparison)
    - 'normalized': Normalized Euclidean distance with feature scaling
    """
    if feature_cols is None:
        feature_cols = ['body_ratio', 'upper_shadow_ratio', 'lower_shadow_ratio',
                       'prev_body', 'gap']

    # Extract feature vectors
    vec1 = pattern1[feature_cols].values.reshape(1, -1)
    vec2 = pattern2[feature_cols].values.reshape(1, -1)

    if method == 'euclidean':
        # Euclidean distance
        distance = euclidean_distances(vec1, vec2)[0, 0]
        return distance

    elif method == 'cosine':
        # Cosine similarity (0 to 1, higher is more similar)
        similarity = cosine_similarity(vec1, vec2)[0, 0]
        return similarity

    elif method == 'normalized':
        # Normalized Euclidean distance using StandardScaler
        scaler = StandardScaler()
        combined = np.vstack([vec1, vec2])
        scaled = scaler.fit_transform(combined)
        distance = euclidean_distances(scaled[0:1], scaled[1:2])[0, 0]
        return distance

    elif method == 'dtw':
        # Dynamic Time Warping (simple implementation)
        # Good for comparing sequences with slight shifts
        distance = dtw_distance(vec1.flatten(), vec2.flatten())
        return distance

    else:
        raise ValueError(f"Unknown similarity method: {method}")

def dtw_distance(seq1, seq2):
    """
    Dynamic Time Warping distance calculation
    """
    n, m = len(seq1), len(seq2)
    dtw_matrix = np.zeros((n + 1, m + 1))

    for i in range(n + 1):
        for j in range(m + 1):
            dtw_matrix[i, j] = np.inf
    dtw_matrix[0, 0] = 0

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = abs(seq1[i-1] - seq2[j-1])
            dtw_matrix[i, j] = cost + min(dtw_matrix[i-1, j],
                                          dtw_matrix[i, j-1],
                                          dtw_matrix[i-1, j-1])

    return dtw_matrix[n, m]

def find_similar_patterns(target_pattern, data_pool, top_n=10, method='normalized', feature_cols=None):
    """
    Find the most similar K-line patterns from a data pool compared to a target pattern.

    Returns top_n most similar patterns with their similarity scores.
    """
    if feature_cols is None:
        feature_cols = ['body_ratio', 'upper_shadow_ratio', 'lower_shadow_ratio',
                       'prev_body', 'gap']

    # Remove NaN values
    data_pool_clean = data_pool.dropna(subset=feature_cols).copy()
    target_clean = target_pattern.dropna()

    if len(data_pool_clean) == 0:
        return pd.DataFrame()

    similarities = []

    for idx, row in data_pool_clean.iterrows():
        try:
            score = calculate_pattern_similarity(target_clean, row, method=method, feature_cols=feature_cols)
            similarities.append({
                'index': idx,
                'similarity_score': score,
                'date': row.get('Date', None),
                'return_3d': row.get('return_3d', None)
            })
        except:
            continue

    # Convert to DataFrame
    sim_df = pd.DataFrame(similarities)

    if len(sim_df) == 0:
        return pd.DataFrame()

    # Sort based on method (euclidean/normalized: lower is better, cosine: higher is better)
    if method == 'cosine':
        sim_df = sim_df.sort_values('similarity_score', ascending=False)
    else:
        sim_df = sim_df.sort_values('similarity_score', ascending=True)

    return sim_df.head(top_n)

def find_predictive_patterns(train_data):
    """
    Find K-line patterns that predict large rises or falls in training data
    """
    # Filter out rows without future return data
    valid_data = train_data.dropna(subset=['return_3d']).copy()

    # Separate patterns leading to large rises vs large falls
    rise_patterns = valid_data[valid_data['large_rise'] == True].copy()
    fall_patterns = valid_data[valid_data['large_fall'] == True].copy()

    print(f"\n  Total valid patterns: {len(valid_data)}")
    print(f"  Patterns leading to large rise (>5%): {len(rise_patterns)}")
    print(f"  Patterns leading to large fall (<-5%): {len(fall_patterns)}")

    return rise_patterns, fall_patterns, valid_data

def create_pattern_prototypes(rise_patterns, fall_patterns, feature_cols, top_n=10):
    """
    Create prototype patterns from the strongest bullish and bearish signals.
    These prototypes will be used for similarity matching.
    """
    rise_patterns_clean = rise_patterns.dropna(subset=feature_cols).copy()
    fall_patterns_clean = fall_patterns.dropna(subset=feature_cols).copy()

    # Sort by return magnitude and take top patterns
    rise_prototypes = rise_patterns_clean.nlargest(top_n, 'return_3d')
    fall_prototypes = fall_patterns_clean.nsmallest(top_n, 'return_3d')

    print(f"\n  Created {len(rise_prototypes)} bullish prototypes")
    print(f"  Created {len(fall_prototypes)} bearish prototypes")

    return rise_prototypes, fall_prototypes

def similarity_based_screening(prototypes, historical_data, feature_cols,
                               similarity_threshold=0.05, method='euclidean',
                               pattern_type='bullish'):
    """
    Screen historical data by finding patterns similar to prototypes.

    Returns patterns that match prototypes and their prediction accuracy.
    """
    historical_clean = historical_data.dropna(subset=feature_cols + ['return_3d']).copy()

    matches = []

    # For each historical pattern, check similarity to all prototypes
    for hist_idx, hist_row in historical_clean.iterrows():
        min_distance = float('inf')
        best_prototype_idx = None

        for proto_idx, proto_row in prototypes.iterrows():
            try:
                distance = calculate_pattern_similarity(hist_row, proto_row,
                                                       method=method,
                                                       feature_cols=feature_cols)

                # For cosine similarity, convert to distance (1 - similarity)
                if method == 'cosine':
                    distance = 1 - distance

                if distance < min_distance:
                    min_distance = distance
                    best_prototype_idx = proto_idx

            except:
                continue

        # If similar enough to a prototype, record it as a match
        if min_distance < similarity_threshold:
            matches.append({
                'hist_idx': hist_idx,
                'date': hist_row.get('Date'),
                'similarity_distance': min_distance,
                'return_3d': hist_row['return_3d'],
                'large_rise': hist_row.get('large_rise', False),
                'large_fall': hist_row.get('large_fall', False),
                'prototype_idx': best_prototype_idx
            })

    matches_df = pd.DataFrame(matches)

    if len(matches_df) == 0:
        return matches_df, 0, 0

    # Calculate accuracy
    if pattern_type == 'bullish':
        correct_predictions = matches_df['large_rise'].sum()
    else:  # bearish
        correct_predictions = matches_df['large_fall'].sum()

    frequency = len(matches_df)
    accuracy = correct_predictions / frequency if frequency > 0 else 0

    return matches_df, frequency, accuracy

def second_screening(rise_prototypes, fall_prototypes, historical_data, feature_cols,
                    similarity_threshold=0.05, min_frequency=3, min_accuracy=0.15):
    """
    Perform second screening: reinsert identified patterns into historical data
    and find patterns with high frequency and prediction accuracy.

    Note: Using Euclidean (not normalized) distance after Close normalization:
    - similarity_threshold: 0.05 (Euclidean distance on Close-normalized features)
    - min_frequency: 3 (low threshold to find patterns)
    - min_accuracy: 0.15 (15% - must be 3x better than 5% base rate)
    """
    print("\n" + "="*60)
    print("SECOND SCREENING: Similarity-Based Pattern Validation")
    print("="*60)
    print(f"  Similarity threshold: {similarity_threshold}")
    print(f"  Minimum frequency: {min_frequency}")
    print(f"  Minimum accuracy: {min_accuracy:.1%}")

    results = []

    # Debug: Check if we have any prototypes
    print(f"\n  Bullish prototypes to screen: {len(rise_prototypes)}")
    print(f"  Bearish prototypes to screen: {len(fall_prototypes)}")
    print(f"  Historical data samples: {len(historical_data)}")

    # Screen for bullish patterns
    print("\n  Screening BULLISH patterns...")
    bullish_screened = 0
    for idx, prototype in rise_prototypes.iterrows():
        matches_df, freq, acc = similarity_based_screening(
            rise_prototypes.loc[[idx]],
            historical_data,
            feature_cols,
            similarity_threshold=similarity_threshold,
            pattern_type='bullish'
        )

        bullish_screened += 1

        # Debug output - show all 10 patterns
        print(f"    Pattern {bullish_screened}: freq={freq}, acc={acc:.2%}, threshold_met={freq >= min_frequency and acc >= min_accuracy}")

        if freq >= min_frequency and acc >= min_accuracy:
            # Calculate average return for matched patterns
            avg_return = matches_df['return_3d'].mean() if len(matches_df) > 0 else 0

            results.append({
                'pattern_type': 'bullish',
                'prototype_idx': idx,
                'prototype_date': prototype.get('Date'),
                'prototype_return': prototype['return_3d'],
                'frequency': freq,
                'accuracy': acc,
                'avg_return': avg_return,
                'matches': matches_df
            })

    print(f"  >>{len([r for r in results if r['pattern_type'] == 'bullish'])} bullish patterns passed screening")

    # Screen for bearish patterns
    print("  Screening BEARISH patterns...")
    bearish_screened = 0
    for idx, prototype in fall_prototypes.iterrows():
        matches_df, freq, acc = similarity_based_screening(
            fall_prototypes.loc[[idx]],
            historical_data,
            feature_cols,
            similarity_threshold=similarity_threshold,
            pattern_type='bearish'
        )

        bearish_screened += 1

        # Debug output - show all 10 patterns
        print(f"    Pattern {bearish_screened}: freq={freq}, acc={acc:.2%}, threshold_met={freq >= min_frequency and acc >= min_accuracy}")

        if freq >= min_frequency and acc >= min_accuracy:
            # Calculate average return for matched patterns
            avg_return = matches_df['return_3d'].mean() if len(matches_df) > 0 else 0

            results.append({
                'pattern_type': 'bearish',
                'prototype_idx': idx,
                'prototype_date': prototype.get('Date'),
                'prototype_return': prototype['return_3d'],
                'frequency': freq,
                'accuracy': acc,
                'avg_return': avg_return,
                'matches': matches_df
            })

    print(f"  >>{len([r for r in results if r['pattern_type'] == 'bearish'])} bearish patterns passed screening")

    # Create results DataFrame with profitability metrics
    results_df = pd.DataFrame([{
        'pattern_type': r['pattern_type'],
        'prototype_idx': r['prototype_idx'],
        'prototype_date': r['prototype_date'],
        'prototype_return': r['prototype_return'],
        'frequency': r['frequency'],
        'accuracy': r['accuracy'],
        'avg_return': r['avg_return'],
        'score': r['frequency'] * r['accuracy'],
        'profitability': abs(r['avg_return']) * r['accuracy']  # Profitability metric
    } for r in results])

    if len(results_df) > 0:
        results_df = results_df.sort_values('score', ascending=False)

    return results, results_df

def get_top_patterns_by_profitability(results_df, top_n=10):
    """
    Sort and extract top N bullish and bearish patterns by profitability.
    """
    if len(results_df) == 0:
        return pd.DataFrame(), pd.DataFrame()

    bullish = results_df[results_df['pattern_type'] == 'bullish'].copy()
    bearish = results_df[results_df['pattern_type'] == 'bearish'].copy()

    # Sort bullish by profitability (higher avg_return is better)
    bullish_sorted = bullish.sort_values('profitability', ascending=False).head(top_n)

    # Sort bearish by profitability (more negative avg_return is better)
    bearish_sorted = bearish.sort_values('profitability', ascending=False).head(top_n)

    return bullish_sorted, bearish_sorted

def print_screening_results(results_df):
    """
    Print the second screening results sorted by profitability
    """
    print("\n" + "="*60)
    print("SECOND SCREENING RESULTS")
    print("="*60)

    if len(results_df) == 0:
        print("\n  No patterns passed the screening criteria")
        return pd.DataFrame(), pd.DataFrame()

    bullish = results_df[results_df['pattern_type'] == 'bullish']
    bearish = results_df[results_df['pattern_type'] == 'bearish']

    print(f"\n  Total patterns passed: {len(results_df)}")
    print(f"  Bullish patterns: {len(bullish)}")
    print(f"  Bearish patterns: {len(bearish)}")

    # Get top 10 by profitability
    top_bullish, top_bearish = get_top_patterns_by_profitability(results_df, top_n=10)

    if len(top_bullish) > 0:
        print("\n" + "="*60)
        print("TOP 10 BULLISH K-LINE PATTERNS (Sorted by Profitability)")
        print("="*60)
        print(f"{'Rank':<6}{'Date':<12}{'Freq':<8}{'Acc':<10}{'Avg Return':<12}{'Profitability':<15}")
        print("-" * 80)

        for rank, (i, row) in enumerate(top_bullish.iterrows(), 1):
            print(f"{rank:<6}{str(row['prototype_date'])[:10]:<12}{row['frequency']:<8}"
                  f"{row['accuracy']:<10.2%}{row['avg_return']:<12.2%}{row['profitability']:<15.4f}")
    else:
        print("\n  No bullish patterns to display")

    if len(top_bearish) > 0:
        print("\n" + "="*60)
        print("TOP 10 BEARISH K-LINE PATTERNS (Sorted by Profitability)")
        print("="*60)
        print(f"{'Rank':<6}{'Date':<12}{'Freq':<8}{'Acc':<10}{'Avg Return':<12}{'Profitability':<15}")
        print("-" * 80)

        for rank, (i, row) in enumerate(top_bearish.iterrows(), 1):
            print(f"{rank:<6}{str(row['prototype_date'])[:10]:<12}{row['frequency']:<8}"
                  f"{row['accuracy']:<10.2%}{row['avg_return']:<12.2%}{row['profitability']:<15.4f}")
    else:
        print("\n  No bearish patterns to display")

    print("\n" + "="*60)

    return top_bullish, top_bearish

def analyze_pattern_predictiveness(rise_patterns, fall_patterns, pattern_cols):
    """
    Analyze which candlestick patterns are most predictive of large moves
    """
    print("\n" + "="*60)
    print("PREDICTIVE PATTERN ANALYSIS")
    print("="*60)

    print("\nPatterns associated with LARGE RISES (>5%):")
    for pattern in pattern_cols:
        if pattern in rise_patterns.columns:
            count = rise_patterns[pattern].sum()
            if count > 0:
                percentage = (count / len(rise_patterns)) * 100
                print(f"  {pattern.replace('_', ' ').title()}: {count} occurrences ({percentage:.1f}%)")

    print("\nPatterns associated with LARGE FALLS (<-5%):")
    for pattern in pattern_cols:
        if pattern in fall_patterns.columns:
            count = fall_patterns[pattern].sum()
            if count > 0:
                percentage = (count / len(fall_patterns)) * 100
                print(f"  {pattern.replace('_', ' ').title()}: {count} occurrences ({percentage:.1f}%)")

    print("="*60)

def test_top_patterns_on_test_set(top_bullish, top_bearish, test_data, train_data,
                                   feature_cols, similarity_threshold=1.5):
    """
    Test the identified top K-line patterns on the 2025 test dataset using similarity matching.
    Check if patterns predict correctly in the test set.
    """
    print("\n" + "="*60)
    print("TESTING TOP PATTERNS ON 2025 TEST DATASET")
    print("="*60)

    test_clean = test_data.dropna(subset=feature_cols + ['return_3d']).copy()

    if len(test_clean) == 0:
        print("\n  No valid test data available")
        return pd.DataFrame(), pd.DataFrame()

    print(f"\n  Test samples: {len(test_clean)}")
    print(f"  Similarity threshold: {similarity_threshold}")

    # Test bullish patterns
    bullish_results = []
    print("\n  Testing TOP BULLISH patterns...")

    for idx, pattern in top_bullish.iterrows():
        proto_idx = pattern['prototype_idx']

        try:
            # Get the prototype pattern from training data
            prototype = train_data.loc[[proto_idx]]

            # Find similar patterns in test data
            matches_df, freq, acc = similarity_based_screening(
                prototype,
                test_clean,
                feature_cols,
                similarity_threshold=similarity_threshold,
                pattern_type='bullish'
            )

            if freq > 0:
                avg_return_test = matches_df['return_3d'].mean()

                bullish_results.append({
                    'pattern_rank': len(bullish_results) + 1,
                    'prototype_date': pattern['prototype_date'],
                    'train_frequency': pattern['frequency'],
                    'train_accuracy': pattern['accuracy'],
                    'train_avg_return': pattern['avg_return'],
                    'test_frequency': freq,
                    'test_accuracy': acc,
                    'test_avg_return': avg_return_test,
                    'accuracy_match': abs(pattern['accuracy'] - acc) < 0.2,  # Within 20%
                    'return_match': avg_return_test > 0  # Positive return as expected
                })
        except:
            continue

    # Test bearish patterns
    bearish_results = []
    print("  Testing TOP BEARISH patterns...")

    for idx, pattern in top_bearish.iterrows():
        proto_idx = pattern['prototype_idx']

        try:
            # Get the prototype pattern from training data
            prototype = train_data.loc[[proto_idx]]

            # Find similar patterns in test data
            matches_df, freq, acc = similarity_based_screening(
                prototype,
                test_clean,
                feature_cols,
                similarity_threshold=similarity_threshold,
                pattern_type='bearish'
            )

            if freq > 0:
                avg_return_test = matches_df['return_3d'].mean()

                bearish_results.append({
                    'pattern_rank': len(bearish_results) + 1,
                    'prototype_date': pattern['prototype_date'],
                    'train_frequency': pattern['frequency'],
                    'train_accuracy': pattern['accuracy'],
                    'train_avg_return': pattern['avg_return'],
                    'test_frequency': freq,
                    'test_accuracy': acc,
                    'test_avg_return': avg_return_test,
                    'accuracy_match': abs(pattern['accuracy'] - acc) < 0.2,  # Within 20%
                    'return_match': avg_return_test < 0  # Negative return as expected
                })
        except:
            continue

    bullish_test_df = pd.DataFrame(bullish_results)
    bearish_test_df = pd.DataFrame(bearish_results)

    # Print results
    print("\n" + "="*60)
    print("TOP PATTERNS TEST RESULTS")
    print("="*60)

    if len(bullish_test_df) > 0:
        print(f"\n  BULLISH Patterns Found in Test Set: {len(bullish_test_df)}")
        print("  " + "-"*80)
        print(f"  {'Rank':<6}{'Train Acc':<12}{'Test Acc':<12}{'Train Ret':<12}{'Test Ret':<12}{'Match':<10}")
        print("  " + "-"*80)

        for _, row in bullish_test_df.head(10).iterrows():
            match_symbol = "[OK]" if (row['accuracy_match'] and row['return_match']) else "[X]"
            print(f"  {row['pattern_rank']:<6}{row['train_accuracy']:<12.2%}{row['test_accuracy']:<12.2%}"
                  f"{row['train_avg_return']:<12.2%}{row['test_avg_return']:<12.2%}{match_symbol:<10}")

        # Calculate overall success rate
        success_rate = (bullish_test_df['return_match'].sum() / len(bullish_test_df)) * 100
        print(f"\n  Bullish Pattern Success Rate: {success_rate:.1f}%")

    if len(bearish_test_df) > 0:
        print(f"\n  BEARISH Patterns Found in Test Set: {len(bearish_test_df)}")
        print("  " + "-"*80)
        print(f"  {'Rank':<6}{'Train Acc':<12}{'Test Acc':<12}{'Train Ret':<12}{'Test Ret':<12}{'Match':<10}")
        print("  " + "-"*80)

        for _, row in bearish_test_df.head(10).iterrows():
            match_symbol = "[OK]" if (row['accuracy_match'] and row['return_match']) else "[X]"
            print(f"  {row['pattern_rank']:<6}{row['train_accuracy']:<12.2%}{row['test_accuracy']:<12.2%}"
                  f"{row['train_avg_return']:<12.2%}{row['test_avg_return']:<12.2%}{match_symbol:<10}")

        # Calculate overall success rate
        success_rate = (bearish_test_df['return_match'].sum() / len(bearish_test_df)) * 100
        print(f"\n  Bearish Pattern Success Rate: {success_rate:.1f}%")

    print("\n" + "="*60)

    return bullish_test_df, bearish_test_df

def test_patterns_on_test_set(test_data, pattern_cols):
    """
    Test pattern predictions on the test dataset (generic patterns)
    """
    valid_test = test_data.dropna(subset=['return_3d']).copy()

    if len(valid_test) == 0:
        print("\n  No valid test data with 3-day future returns available")
        return

    print("\n" + "="*60)
    print("TEST SET EVALUATION (Generic Patterns)")
    print("="*60)
    print(f"  Test samples: {len(valid_test)}")
    print(f"  Large rises in test: {valid_test['large_rise'].sum()}")
    print(f"  Large falls in test: {valid_test['large_fall'].sum()}")

    print("\n  Pattern occurrence in test set:")
    for pattern in pattern_cols:
        if pattern in valid_test.columns:
            count = valid_test[pattern].sum()
            if count > 0:
                # Calculate accuracy for this pattern
                pattern_samples = valid_test[valid_test[pattern] == True]
                if len(pattern_samples) > 0:
                    rise_rate = (pattern_samples['large_rise'].sum() / len(pattern_samples)) * 100
                    fall_rate = (pattern_samples['large_fall'].sum() / len(pattern_samples)) * 100
                    print(f"  {pattern.replace('_', ' ').title()}: {count} occurrences")
                    print(f"    -> Rise rate: {rise_rate:.1f}%, Fall rate: {fall_rate:.1f}%")

    print("="*60)

def print_summary(data):
    """
    Print summary of identified patterns
    """
    print("\n" + "="*60)
    print("CANDLESTICK PATTERN SUMMARY")
    print("="*60)

    pattern_cols = ['hammer', 'shooting_star', 'doji',
                   'bullish_engulfing', 'bearish_engulfing']

    for pattern in pattern_cols:
        if pattern in data.columns:
            count = data[pattern].sum()
            percentage = (count / len(data)) * 100
            print(f"{pattern.replace('_', ' ').title()}: {count} ({percentage:.1f}%)")

    print("="*60)

def cross_stock_pattern_similarity_analysis(stock_results, similarity_threshold=1.5):
    """
    Analyze whether similar K-line patterns appear across different stocks.
    Compares top patterns from all analyzed stocks.
    """
    if len(stock_results) < 2:
        return None

    print("\n" + "="*70)
    print("CROSS-STOCK PATTERN SIMILARITY ANALYSIS")
    print("="*70)

    # Extract all patterns from all stocks
    all_patterns = []
    stock_pattern_map = {}

    for result in stock_results:
        ticker = result['ticker']

        # Add bullish patterns
        for idx, pattern in result['top_bullish'].iterrows():
            all_patterns.append({
                'stock': ticker,
                'type': 'bullish',
                'pattern_idx': idx,
                'prototype_idx': pattern['prototype_idx'],
                'profitability': pattern['profitability'],
                'accuracy': pattern['accuracy'],
                'avg_return': pattern['avg_return'],
                'frequency': pattern['frequency']
            })

        # Add bearish patterns
        for idx, pattern in result['top_bearish'].iterrows():
            all_patterns.append({
                'stock': ticker,
                'type': 'bearish',
                'pattern_idx': idx,
                'prototype_idx': pattern['prototype_idx'],
                'profitability': pattern['profitability'],
                'accuracy': pattern['accuracy'],
                'avg_return': pattern['avg_return'],
                'frequency': pattern['frequency']
            })

        stock_pattern_map[ticker] = result

    if len(all_patterns) == 0:
        print("  No patterns found across stocks to compare")
        return None

    # Compare patterns across stocks
    print(f"\n  Total patterns across {len(stock_results)} stocks: {len(all_patterns)}")
    print(f"  Comparing patterns using similarity threshold: {similarity_threshold}")

    similar_pattern_groups = []

    # Compare each pattern against patterns from other stocks
    for i, pattern1 in enumerate(all_patterns):
        for j, pattern2 in enumerate(all_patterns):
            if i >= j:  # Skip self-comparison and duplicates
                continue

            # Only compare patterns from different stocks
            if pattern1['stock'] == pattern2['stock']:
                continue

            # Only compare patterns of the same type
            if pattern1['type'] != pattern2['type']:
                continue

            try:
                # Get the actual pattern data
                stock1_result = stock_pattern_map[pattern1['stock']]
                stock2_result = stock_pattern_map[pattern2['stock']]

                proto_idx1 = pattern1['prototype_idx']
                proto_idx2 = pattern2['prototype_idx']

                # Get pattern feature vectors
                pattern1_data = stock1_result['train_data'].loc[proto_idx1]
                pattern2_data = stock2_result['train_data'].loc[proto_idx2]

                feature_cols = stock1_result['feature_cols']

                # Calculate similarity
                distance = calculate_pattern_similarity(
                    pattern1_data, pattern2_data,
                    method='normalized',
                    feature_cols=feature_cols
                )

                # If patterns are similar
                if distance < similarity_threshold:
                    similar_pattern_groups.append({
                        'stock1': pattern1['stock'],
                        'stock2': pattern2['stock'],
                        'pattern_type': pattern1['type'],
                        'similarity_distance': distance,
                        'stock1_profitability': pattern1['profitability'],
                        'stock2_profitability': pattern2['profitability'],
                        'stock1_accuracy': pattern1['accuracy'],
                        'stock2_accuracy': pattern2['accuracy'],
                        'stock1_return': pattern1['avg_return'],
                        'stock2_return': pattern2['avg_return']
                    })
            except:
                continue

    # Create summary
    similar_df = pd.DataFrame(similar_pattern_groups)

    print("\n" + "="*70)
    print("CROSS-STOCK SIMILARITY RESULTS")
    print("="*70)

    if len(similar_df) == 0:
        print("\n  [X]No similar patterns found across different stocks")
        print(f"  (Similarity threshold: {similarity_threshold})")
        result_summary = {
            'total_comparisons': len(all_patterns) * (len(all_patterns) - 1) // 2,
            'similar_patterns_found': 0,
            'stocks_analyzed': [r['ticker'] for r in stock_results]
        }
    else:
        print(f"\n  [OK]Found {len(similar_df)} similar pattern pairs across stocks!")

        # Group by stock pairs
        stock_pairs = similar_df.groupby(['stock1', 'stock2']).size().reset_index(name='count')
        stock_pairs = stock_pairs.sort_values('count', ascending=False)

        print(f"\n  Similar Pattern Counts by Stock Pair:")
        print("  " + "-"*66)
        print(f"  {'Stock Pair':<25}{'Bullish':<15}{'Bearish':<15}{'Total':<11}")
        print("  " + "-"*66)

        for _, pair in stock_pairs.iterrows():
            stock1, stock2 = pair['stock1'], pair['stock2']
            bullish_count = len(similar_df[(similar_df['stock1'] == stock1) &
                                          (similar_df['stock2'] == stock2) &
                                          (similar_df['pattern_type'] == 'bullish')])
            bearish_count = len(similar_df[(similar_df['stock1'] == stock1) &
                                          (similar_df['stock2'] == stock2) &
                                          (similar_df['pattern_type'] == 'bearish')])
            total = bullish_count + bearish_count
            print(f"  {stock1} <-> {stock2:<15}{bullish_count:<15}{bearish_count:<15}{total:<11}")

        # Most similar patterns
        print(f"\n  Top 10 Most Similar Pattern Pairs:")
        print("  " + "-"*66)

        top_similar = similar_df.nsmallest(10, 'similarity_distance')
        for idx, row in top_similar.iterrows():
            print(f"  {row['stock1']} <-> {row['stock2']} ({row['pattern_type']})")
            print(f"    Similarity: {row['similarity_distance']:.4f}")
            print(f"    Returns: {row['stock1_return']:.2%} vs {row['stock2_return']:.2%}")
            print(f"    Accuracy: {row['stock1_accuracy']:.2%} vs {row['stock2_accuracy']:.2%}")
            print()

        result_summary = {
            'total_comparisons': len(all_patterns) * (len(all_patterns) - 1) // 2,
            'similar_patterns_found': len(similar_df),
            'stocks_analyzed': [r['ticker'] for r in stock_results],
            'most_similar_pair': (similar_df.iloc[similar_df['similarity_distance'].idxmin()]['stock1'],
                                 similar_df.iloc[similar_df['similarity_distance'].idxmin()]['stock2']),
            'avg_similarity_distance': similar_df['similarity_distance'].mean()
        }

    print("="*70)

    return similar_df, result_summary

def create_combined_top10_visualization(stock_results, pattern_type='bullish'):
    """
    Create a visualization of the top 10 K-line patterns across ALL stocks.

    Args:
        stock_results: List of result dictionaries from each stock analysis
        pattern_type: 'bullish' or 'bearish'

    Returns:
        Figure object
    """
    # Combine all patterns from all stocks
    all_patterns = []

    for result in stock_results:
        ticker = result['ticker']
        patterns_df = result[f'top_{pattern_type}']
        train_data = result['train_data']

        # Add each pattern with stock info
        for idx, pattern in patterns_df.iterrows():
            all_patterns.append({
                'ticker': ticker,
                'pattern': pattern,
                'train_data': train_data,
                'profitability': pattern['profitability'],
                'accuracy': pattern['accuracy'],
                'avg_return': pattern['avg_return'],
                'frequency': pattern['frequency'],
                'prototype_idx': pattern['prototype_idx'],
                'prototype_date': pattern['prototype_date']
            })

    if len(all_patterns) == 0:
        print(f"  No {pattern_type} patterns found across any stocks")
        return None

    # Sort by profitability and get top 10
    all_patterns_sorted = sorted(all_patterns, key=lambda x: x['profitability'], reverse=True)
    top_10 = all_patterns_sorted[:10]

    # Create visualization
    num_patterns = len(top_10)
    fig, axes = plt.subplots(2, 5, figsize=(20, 8))
    fig.suptitle(f'Top 10 {pattern_type.upper()} K-Line Patterns Across ALL Stocks\n(Sorted by Profitability)',
                 fontsize=16, fontweight='bold')

    axes_flat = axes.flatten()

    for idx, pattern_info in enumerate(top_10):
        ax = axes_flat[idx]

        ticker = pattern_info['ticker']
        pattern = pattern_info['pattern']
        train_data = pattern_info['train_data']
        proto_idx = pattern_info['prototype_idx']

        # Find the pattern in full data
        try:
            pattern_row = train_data.loc[proto_idx]
            context_start = max(0, proto_idx - 2)
            context_end = min(len(train_data), proto_idx + 3)
            subset = train_data.iloc[context_start:context_end]

            # Calculate the offset for the main pattern
            main_pattern_offset = proto_idx - context_start

            # Draw candlesticks
            for i, (p_idx, row) in enumerate(subset.iterrows()):
                # Highlight the main pattern day
                if i == main_pattern_offset:
                    color = 'blue' if row['Close'] >= row['Open'] else 'orange'
                    linewidth = 2
                else:
                    color = 'green' if row['Close'] >= row['Open'] else 'red'
                    linewidth = 1

                # Draw high-low line
                ax.plot([i, i], [row['Low'], row['High']], color=color, linewidth=linewidth)

                # Draw open-close box
                height = abs(row['Close'] - row['Open'])
                bottom = min(row['Close'], row['Open'])
                rect = Rectangle((i - 0.3, bottom), 0.6, height,
                                facecolor=color, edgecolor=color, linewidth=linewidth)
                ax.add_patch(rect)

            # Format the subplot with stock ticker
            pattern_date = str(pattern_info['prototype_date'])[:10] if pd.notna(pattern_info['prototype_date']) else 'N/A'
            title = (f"#{idx+1} | {ticker} | {pattern_date}\n"
                    f"Ret: {pattern_info['avg_return']:.2%} | Acc: {pattern_info['accuracy']:.1%}\n"
                    f"Freq: {pattern_info['frequency']} | Prof: {pattern_info['profitability']:.4f}")

            ax.set_title(title, fontsize=8)
            ax.set_xlim(-0.5, len(subset) - 0.5)
            ax.set_xticks([])
            ax.set_ylabel('Price', fontsize=8)
            ax.grid(True, alpha=0.3)

        except Exception as e:
            ax.text(0.5, 0.5, f'Error loading\npattern #{idx+1}\n{ticker}',
                   ha='center', va='center', transform=ax.transAxes)
            ax.set_xticks([])
            ax.set_yticks([])

    # Hide unused subplots
    for idx in range(num_patterns, 10):
        axes_flat[idx].axis('off')

    plt.tight_layout()
    return fig

def analyze_single_stock(ticker, start_date, end_date, train_start, train_end, test_start, test_end, output_dir):
    """
    Analyze a single stock and save all outputs to its dedicated folder.
    """
    # Create output directory for this stock
    os.makedirs(output_dir, exist_ok=True)

    print(f"\n{'='*60}")
    print(f"ANALYZING {ticker}")
    print(f"Output directory: {output_dir}")
    print('='*60)

    # Step 1: Download stock data
    print("\n" + "="*60)
    print("STEP 1: Downloading Stock Data")
    print("="*60)
    df = download_stock_data(ticker, start_date, end_date)

    # Filter ex-dividend and split adjustments
    print("\n  Filtering ex-dividend and split adjustments...")
    df = filter_ex_dividend_splits(df)

    print("\nRaw OHLCV Data (first 5 rows):")
    print(df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']].head())

    # Step 2: Compute candlestick features
    print("\n" + "="*60)
    print("STEP 2: Computing Candlestick Features")
    print("="*60)
    candlestick_data = compute_candlestick_features(df)
    print("\nCandlestick Features (first 5 rows):")
    print(candlestick_data[['Date', 'body', 'upper_shadow', 'lower_shadow',
                            'is_bullish', 'is_bearish']].head())

    # Step 3: Split into training and testing datasets
    print("\n" + "="*60)
    print("STEP 3: Split Training and Testing Data")
    print("="*60)

    train_data = candlestick_data[
        (candlestick_data['Date'] >= train_start) &
        (candlestick_data['Date'] <= train_end)
    ].copy()

    test_data = candlestick_data[
        (candlestick_data['Date'] >= test_start) &
        (candlestick_data['Date'] <= test_end)
    ].copy()

    print(f"\n  Training samples: {len(train_data)} (from {train_start} to {train_end})")
    print(f"  Testing samples: {len(test_data)} (from {test_start} to {test_end})")

    # Step 4: Identify patterns in both datasets
    print("\n" + "="*60)
    print("STEP 4: Identifying Candlestick Patterns")
    print("="*60)
    train_data = identify_patterns(train_data)
    test_data = identify_patterns(test_data)

    pattern_cols = ['hammer', 'shooting_star', 'doji',
                   'bullish_engulfing', 'bearish_engulfing']

    print("\nTraining Set Pattern Summary:")
    print_summary(train_data)

    # Step 5: Find predictive patterns in training data
    print("\n" + "="*60)
    print("STEP 5: Finding Predictive Patterns (Training)")
    print("="*60)
    rise_patterns, fall_patterns, valid_train = find_predictive_patterns(train_data)
    analyze_pattern_predictiveness(rise_patterns, fall_patterns, pattern_cols)

    # Step 5.5: Create prototypes and perform second screening
    print("\n" + "="*60)
    print("STEP 5.5: Creating Pattern Prototypes")
    print("="*60)

    feature_cols = ['body_ratio', 'upper_shadow_ratio', 'lower_shadow_ratio',
                   'prev_body', 'prev_upper_shadow', 'prev_lower_shadow',
                   'gap', 'close_diff_prev_close', 'vol_ratio', 'trend5']

    # Initialize empty DataFrames in case of failure
    top_bullish = pd.DataFrame()
    top_bearish = pd.DataFrame()
    screening_df = pd.DataFrame()
    bullish_test_results = pd.DataFrame()
    bearish_test_results = pd.DataFrame()

    try:
        rise_prototypes, fall_prototypes = create_pattern_prototypes(
            rise_patterns, fall_patterns, feature_cols, top_n=10
        )

        # Perform second screening
        screening_results, screening_df = second_screening(
            rise_prototypes, fall_prototypes, valid_train, feature_cols,
            similarity_threshold=0.05, min_frequency=3, min_accuracy=0.15
        )

        top_bullish, top_bearish = print_screening_results(screening_df)
    except Exception as e:
        print(f"\n  Warning: Pattern screening encountered an issue: {e}")
        print("  Continuing with empty pattern lists...")

    # Step 6: Test TOP PATTERNS on 2025 test dataset
    print("\n" + "="*60)
    print("STEP 6: Testing TOP Patterns on 2025 Test Dataset")
    print("="*60)

    if len(top_bullish) > 0 or len(top_bearish) > 0:
        try:
            bullish_test_results, bearish_test_results = test_top_patterns_on_test_set(
                top_bullish, top_bearish, test_data, train_data, feature_cols,
                similarity_threshold=1.5
            )
        except Exception as e:
            print(f"\n  Warning: Testing patterns failed: {e}")
            print("  Continuing without test results...")
    else:
        print("\n  No patterns to test (screening found no valid patterns)")

    # Step 6.5: Test generic patterns on testing dataset
    print("\n" + "="*60)
    print("STEP 6.5: Testing Generic Patterns")
    print("="*60)
    test_patterns_on_test_set(test_data, pattern_cols)

    # Step 6.75: Similarity-based pattern matching demonstration
    print("\n" + "="*60)
    print("STEP 6.75: Similarity-Based Pattern Matching Demo")
    print("="*60)

    if len(test_data) > 0 and len(valid_train) > 0:
        # Take the first test sample and find similar patterns from training
        test_sample = test_data.iloc[0]
        print(f"\n  Finding patterns similar to test sample from {test_sample.get('Date', 'N/A')}...")

        # Compare using different methods
        methods = ['euclidean', 'normalized', 'cosine']

        for method in methods:
            print(f"\n  Using {method.upper()} similarity:")
            similar = find_similar_patterns(test_sample, valid_train, top_n=5,
                                          method=method, feature_cols=feature_cols)

            if len(similar) > 0:
                print(f"    Top 5 similar patterns:")
                for i, row in similar.iterrows():
                    score = row['similarity_score']
                    ret = row['return_3d']
                    date = row['date']
                    print(f"      {date}: similarity={score:.4f}, 3d_return={ret:.2%}")

    # Step 7: Visualize Top Patterns in GUI
    print("\n" + "="*60)
    print("STEP 7: Visualizing Top 10 Patterns in GUI")
    print("="*60)

    # Create GUI for top bullish patterns
    if len(top_bullish) > 0:
        print("\n  Creating GUI visualization for top 10 BULLISH patterns...")
        fig_bullish = create_top_patterns_gui(top_bullish, "Bullish", train_data, ticker)
        if fig_bullish:
            output_file = os.path.join(output_dir, f"{ticker}_top10_bullish_gui.png")
            fig_bullish.savefig(output_file, dpi=150, bbox_inches='tight')
            print(f"  Saved to {output_file}")
            plt.close()

    # Create GUI for top bearish patterns
    if len(top_bearish) > 0:
        print("\n  Creating GUI visualization for top 10 BEARISH patterns...")
        fig_bearish = create_top_patterns_gui(top_bearish, "Bearish", train_data, ticker)
        if fig_bearish:
            output_file = os.path.join(output_dir, f"{ticker}_top10_bearish_gui.png")
            fig_bearish.savefig(output_file, dpi=150, bbox_inches='tight')
            print(f"  Saved to {output_file}")
            plt.close()

    # Optional: Visualize some sample patterns
    if len(rise_patterns) > 0:
        print("\n  Creating sample visualization of patterns leading to large rises...")
        fig = visualize_candlesticks(rise_patterns, start_idx=0, num_candles=min(30, len(rise_patterns)),
                                    title=f"{ticker} - Patterns Leading to Large Rises (>5%)")
        output_file = os.path.join(output_dir, f"{ticker}_rise_patterns_sample.png")
        fig.savefig(output_file, dpi=150, bbox_inches='tight')
        print(f"  Saved to {output_file}")
        plt.close()

    if len(fall_patterns) > 0:
        print("\n  Creating sample visualization of patterns leading to large falls...")
        fig = visualize_candlesticks(fall_patterns, start_idx=0, num_candles=min(30, len(fall_patterns)),
                                    title=f"{ticker} - Patterns Leading to Large Falls (<-5%)")
        output_file = os.path.join(output_dir, f"{ticker}_fall_patterns_sample.png")
        fig.savefig(output_file, dpi=150, bbox_inches='tight')
        print(f"  Saved to {output_file}")
        plt.close()

    # Export data
    print("\n" + "="*60)
    print("EXPORTING RESULTS")
    print("="*60)

    export_summary = []

    # Always export train/test data
    try:
        train_data.to_csv(os.path.join(output_dir, f"{ticker}_train_data.csv"), index=False)
        print(f"  [OK]Saved training data")
        export_summary.append(f"{ticker}_train_data.csv")
    except Exception as e:
        print(f"  [X]Failed to save training data: {e}")

    try:
        test_data.to_csv(os.path.join(output_dir, f"{ticker}_test_data.csv"), index=False)
        print(f"  [OK]Saved testing data")
        export_summary.append(f"{ticker}_test_data.csv")
    except Exception as e:
        print(f"  [X]Failed to save testing data: {e}")

    # Export screening results
    if len(screening_df) > 0:
        try:
            screening_df.to_csv(os.path.join(output_dir, f"{ticker}_screening_results.csv"), index=False)
            print(f"  [OK]Saved screening results")
            export_summary.append(f"{ticker}_screening_results.csv")
        except Exception as e:
            print(f"  [X]Failed to save screening results: {e}")
    else:
        print(f"  - No screening results to save")

    # Export top patterns
    if len(top_bullish) > 0:
        try:
            top_bullish.to_csv(os.path.join(output_dir, f"{ticker}_top10_bullish.csv"), index=False)
            print(f"  [OK]Saved top 10 bullish patterns")
            export_summary.append(f"{ticker}_top10_bullish.csv")
        except Exception as e:
            print(f"  [X]Failed to save bullish patterns: {e}")
    else:
        print(f"  - No bullish patterns to save")

    if len(top_bearish) > 0:
        try:
            top_bearish.to_csv(os.path.join(output_dir, f"{ticker}_top10_bearish.csv"), index=False)
            print(f"  [OK]Saved top 10 bearish patterns")
            export_summary.append(f"{ticker}_top10_bearish.csv")
        except Exception as e:
            print(f"  [X]Failed to save bearish patterns: {e}")
    else:
        print(f"  - No bearish patterns to save")

    # Export test results
    if len(bullish_test_results) > 0:
        try:
            bullish_test_results.to_csv(os.path.join(output_dir, f"{ticker}_bullish_test_results.csv"), index=False)
            print(f"  [OK]Saved bullish test results")
            export_summary.append(f"{ticker}_bullish_test_results.csv")
        except Exception as e:
            print(f"  [X]Failed to save bullish test results: {e}")
    else:
        print(f"  - No bullish test results to save")

    if len(bearish_test_results) > 0:
        try:
            bearish_test_results.to_csv(os.path.join(output_dir, f"{ticker}_bearish_test_results.csv"), index=False)
            print(f"  [OK]Saved bearish test results")
            export_summary.append(f"{ticker}_bearish_test_results.csv")
        except Exception as e:
            print(f"  [X]Failed to save bearish test results: {e}")
    else:
        print(f"  - No bearish test results to save")

    # Create summary file
    summary_content = f"""
Stock Analysis Summary for {ticker}
Generated: {pd.Timestamp.now()}

Output Directory: {output_dir}

Files Exported:
{chr(10).join('  - ' + f for f in export_summary)}

Training Period: {train_start} to {train_end}
Testing Period: {test_start} to {test_end}
Training Samples: {len(train_data)}
Testing Samples: {len(test_data)}

Patterns Found:
  Bullish Patterns: {len(top_bullish)}
  Bearish Patterns: {len(top_bearish)}

Test Results:
  Bullish Test Matches: {len(bullish_test_results)}
  Bearish Test Matches: {len(bearish_test_results)}
"""

    try:
        with open(os.path.join(output_dir, f"{ticker}_analysis_summary.txt"), "w") as f:
            f.write(summary_content)
        print(f"\n  [OK]Saved analysis summary")
    except Exception as e:
        print(f"\n  [X]Failed to save summary: {e}")

    print("\n" + "="*60)
    print(f"COMPLETE - {ticker}")
    print("="*60)
    print(f"Generated {len(export_summary)} output files in {output_dir}")

    # Return data for cross-stock analysis
    return {
        'ticker': ticker,
        'output_dir': output_dir,
        'top_bullish': top_bullish,
        'top_bearish': top_bearish,
        'train_data': train_data,
        'feature_cols': feature_cols,
        'success': True
    }

# Main execution
if __name__ == "__main__":
    print("="*60)
    print("STOCK CANDLESTICK PATTERN ANALYZER")
    print("="*60)

    # Get number of stocks
    num_stocks = int(input("\nHow many stocks do you want to analyze? ").strip())

    # Get stock tickers
    tickers = []
    print("\nIMPORTANT: Verify tickers exist on https://finance.yahoo.com before entering")
    for i in range(num_stocks):
        ticker = input(f"Enter stock ticker #{i+1} (e.g., AAPL, MSFT, TSLA): ").strip().upper()
        if ticker:
            tickers.append(ticker)
        else:
            print(f"  Skipping empty ticker")

    if len(tickers) == 0:
        print("\n[X]No valid tickers entered. Exiting.")
        exit(1)

    # Get date ranges (once for all stocks)
    print("\n" + "="*60)
    print("DATE RANGES (Applied to all stocks)")
    print("="*60)
    start_date = input("Enter overall start date (YYYY-MM-DD) [e.g., 2016-01-01]: ").strip()
    end_date = input("Enter overall end date (YYYY-MM-DD) [e.g., 2025-12-31]: ").strip()
    train_start = input("Enter training start date (YYYY-MM-DD) [e.g., 2016-01-01]: ").strip()
    train_end = input("Enter training end date (YYYY-MM-DD) [e.g., 2024-12-31]: ").strip()
    test_start = input("Enter testing start date (YYYY-MM-DD) [e.g., 2025-01-01]: ").strip()
    test_end = input("Enter testing end date (YYYY-MM-DD) [e.g., 2025-12-31]: ").strip()

    # Process each stock
    print("\n" + "="*60)
    print(f"PROCESSING {num_stocks} STOCK(S)")
    print("="*60)

    stock_results = []

    for ticker in tickers:
        output_dir = os.path.join(os.getcwd(), f"{ticker}_analysis")
        try:
            result = analyze_single_stock(ticker, start_date, end_date, train_start, train_end,
                                        test_start, test_end, output_dir)
            if result:
                stock_results.append(result)
        except Exception as e:
            print(f"\n[X]ERROR analyzing {ticker}: {e}")
            print(f"Continuing to next stock...")
            continue

    print("\n" + "="*60)
    print("ALL STOCKS PROCESSED")
    print("="*60)
    print(f"\nAnalyzed {len(tickers)} stocks:")
    for ticker in tickers:
        print(f"  - {ticker}: {os.path.join(os.getcwd(), f'{ticker}_analysis')}")

    # Perform cross-stock similarity analysis if multiple stocks
    if len(stock_results) > 1:
        print("\n" + "="*70)
        print("STEP: CROSS-STOCK PATTERN SIMILARITY ANALYSIS")
        print("="*70)

        try:
            similarity_results = cross_stock_pattern_similarity_analysis(stock_results, similarity_threshold=1.5)

            if similarity_results:
                similar_df, summary = similarity_results

                # Create filename from all stock tickers
                stock_names = "_".join([r['ticker'] for r in stock_results])
                output_filename = f"{stock_names}_similarity_comparison_result.csv"
                summary_filename = f"{stock_names}_similarity_comparison_summary.txt"

                # Save similarity results to CSV
                if len(similar_df) > 0:
                    similar_df.to_csv(output_filename, index=False)
                    print(f"\n  [OK]Saved similarity comparison to: {output_filename}")
                else:
                    # Still create a file indicating no similarities found
                    with open(summary_filename.replace('.txt', '_no_results.txt'), 'w') as f:
                        f.write("No similar patterns found across stocks.\n")
                        f.write(f"Stocks analyzed: {', '.join([r['ticker'] for r in stock_results])}\n")
                        f.write(f"Similarity threshold used: 1.5\n")
                    print(f"\n  [OK]Saved no-results summary to: {summary_filename.replace('.txt', '_no_results.txt')}")

                # Save summary report
                summary_text = f"""
CROSS-STOCK PATTERN SIMILARITY ANALYSIS SUMMARY
{'='*70}

Analysis Date: {pd.Timestamp.now()}
Stocks Analyzed: {', '.join([r['ticker'] for r in stock_results])}
Total Comparisons Made: {summary['total_comparisons']}
Similar Patterns Found: {summary['similar_patterns_found']}

"""

                if summary['similar_patterns_found'] > 0:
                    summary_text += f"""
FINDINGS:
- [OK]Similar patterns WERE found across different stocks
- Most similar stock pair: {summary['most_similar_pair'][0]} <-> {summary['most_similar_pair'][1]}
- Average similarity distance: {summary['avg_similarity_distance']:.4f}

INTERPRETATION:
The presence of similar K-line patterns across different stocks suggests that:
1. Certain technical patterns are universal across markets
2. Market sentiment affects multiple stocks similarly
3. These patterns may be useful for cross-stock trading strategies

Detailed results saved to: {output_filename}
"""
                else:
                    summary_text += """
FINDINGS:
- [X]NO similar patterns found across different stocks
- Each stock exhibited unique K-line patterns

INTERPRETATION:
The absence of similar patterns suggests that:
1. Each stock has its own unique price movement characteristics
2. Patterns may be stock-specific rather than universal
3. Cross-stock pattern trading strategies may be less effective
"""

                summary_text += f"""
{'='*70}
ANALYSIS COMPLETE
"""

                with open(summary_filename, 'w') as f:
                    f.write(summary_text)
                print(f"  [OK]Saved analysis summary to: {summary_filename}")

        except Exception as e:
            print(f"\n[X]ERROR in cross-stock analysis: {e}")
            import traceback
            traceback.print_exc()

    # Create combined top 10 visualizations across all stocks
    if len(stock_results) >= 1:
        print("\n" + "="*70)
        print("STEP: COMBINED TOP 10 K-LINE PATTERNS ACROSS ALL STOCKS")
        print("="*70)

        try:
            # Create combined top 10 bullish patterns
            print("\n  Creating top 10 BULLISH patterns visualization...")
            fig_bullish = create_combined_top10_visualization(stock_results, pattern_type='bullish')
            if fig_bullish:
                stock_names = "_".join([r['ticker'] for r in stock_results])
                bullish_filename = f"{stock_names}_combined_top10_bullish.png"
                fig_bullish.savefig(bullish_filename, dpi=150, bbox_inches='tight')
                plt.close(fig_bullish)
                print(f"  [OK]Saved to: {bullish_filename}")
            else:
                print(f"  No bullish patterns to visualize")

            # Create combined top 10 bearish patterns
            print("\n  Creating top 10 BEARISH patterns visualization...")
            fig_bearish = create_combined_top10_visualization(stock_results, pattern_type='bearish')
            if fig_bearish:
                stock_names = "_".join([r['ticker'] for r in stock_results])
                bearish_filename = f"{stock_names}_combined_top10_bearish.png"
                fig_bearish.savefig(bearish_filename, dpi=150, bbox_inches='tight')
                plt.close(fig_bearish)
                print(f"  [OK]Saved to: {bearish_filename}")
            else:
                print(f"  No bearish patterns to visualize")

        except Exception as e:
            print(f"\n[X]ERROR creating combined visualizations: {e}")
            import traceback
            traceback.print_exc()

    print("\n" + "="*70)
    print("ALL ANALYSIS COMPLETE")
    print("="*70)
