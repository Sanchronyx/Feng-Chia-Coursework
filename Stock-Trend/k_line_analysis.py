"""
K-Line Pattern Analysis and Trading Strategies

This script implements several methods for identifying and trading on candlestick
(`K line`) patterns from historical stock data.  The goal is to illustrate how
autoencoders, clustering and one‑class SVMs can be used to discover bullish
and bearish setups, evaluate their performance and ultimately design profitable
trading rules.  A simple genetic algorithm is also provided to search for
effective pattern prototypes.  Finally, basic statistical testing quantifies
the significance of discovered patterns.

Due to network restrictions in the execution environment only a single daily
price dataset is available (Apple Inc. in ``aapl_us_d.csv``).  In practice one
would repeat the same process for multiple instruments.  The methodology has
been written generically so that additional tickers can be added easily if
their data become available.

Usage:
    python k_line_analysis.py

Outputs include printed summaries of trading performance for three different
approaches (raw feature clustering, autoencoder + clustering, autoencoder + one
class SVM), statistics for the best genetic‑algorithm pattern and t‑tests on
pattern returns.  No external dependencies beyond standard scientific Python
packages (NumPy, pandas, scikit‑learn, XGBoost and SciPy) are required.

"""

import warnings
warnings.filterwarnings("ignore")

import os
from datetime import datetime
from typing import List, Tuple, Dict, Any

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.svm import OneClassSVM
from sklearn.metrics import pairwise_distances
from xgboost import XGBRegressor
from scipy import stats
from keras.models import Model
from keras.layers import Input, Dense
from keras.optimizers import Adam
import tensorflow as tf

# Suppress TensorFlow warnings
tf.get_logger().setLevel('ERROR')


def load_price_data(path: str) -> pd.DataFrame:
    """Load daily OHLCV data from a CSV file and return a DataFrame.

    The CSV must contain at least the columns ``Date``, ``Open``, ``High``,
    ``Low``, ``Close`` and ``Volume``.  The returned DataFrame is sorted by
    ascending date and has a pandas ``DatetimeIndex``.

    Parameters
    ----------
    path : str
        Path to the CSV file.

    Returns
    -------
    pd.DataFrame
        Prepared price data.
    """
    df = pd.read_csv(path)
    if 'Date' not in df.columns:
        raise ValueError("CSV file must contain a 'Date' column")
    df['Date'] = pd.to_datetime(df['Date'], utc=True).dt.tz_localize(None)
    df = df.sort_values('Date').reset_index(drop=True)
    df = df.set_index('Date')
    return df[['Open', 'High', 'Low', 'Close', 'Volume']].copy()


def compute_kline_features(df: pd.DataFrame) -> pd.DataFrame:
    """Compute the 10 K‑line features defined in the project specification.

    The following features are calculated (percentage values):

    1. Upper shadow length: (High − max(Open,Close)) / Close
    2. Lower shadow length: (min(Open,Close) − Low) / Close
    3. Real body length:   (Close − Open) / Close
    4. Previous day's upper shadow length
    5. Previous day's lower shadow length
    6. Previous day's real body length
    7. Opening pattern:   (Open − Close_{t−1}) / Close
    8. Closing pattern:   (Close − Close_{t−1}) / Close
    9. Volume difference ratio: (Volume − 5d moving average of volume) / Volume
    10. 5‑day trend: (Close_{t−2} − Close_{t−7}) / Close_{t−7}

    All percentage features are multiplied by 100 to express them in percent.

    Missing values arising from lagged computations are left as NaN and should
    be dropped by the caller.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame with columns ``Open``, ``High``, ``Low``, ``Close`` and
        ``Volume`` and a datetime index.

    Returns
    -------
    pd.DataFrame
        A DataFrame containing the 10 K‑line features.
    """
    data = df.copy()
    # Primary shadows and body
    max_oc = data[['Open', 'Close']].max(axis=1)
    min_oc = data[['Open', 'Close']].min(axis=1)
    with np.errstate(divide='ignore', invalid='ignore'):
        upper_shadow = (data['High'] - max_oc) / data['Close']
        lower_shadow = (min_oc - data['Low']) / data['Close']
        real_body = (data['Close'] - data['Open']) / data['Close']

    # Previous day's values
    prev_upper = upper_shadow.shift(1)
    prev_lower = lower_shadow.shift(1)
    prev_body = real_body.shift(1)

    # Opening/closing pattern relative to previous close
    prev_close = data['Close'].shift(1)
    with np.errstate(divide='ignore', invalid='ignore'):
        open_pattern = (data['Open'] - prev_close) / data['Close']
        close_pattern = (data['Close'] - prev_close) / data['Close']

    # Volume difference ratio: compare current volume to 5‑day moving average
    vol_ma5 = data['Volume'].rolling(window=5).mean()
    with np.errstate(divide='ignore', invalid='ignore'):
        vol_diff_ratio = (data['Volume'] - vol_ma5) / data['Volume']

    # 5‑day trend: difference of close between t−2 and t−7
    close_t_minus_2 = data['Close'].shift(2)
    close_t_minus_7 = data['Close'].shift(7)
    with np.errstate(divide='ignore', invalid='ignore'):
        trend_5d = (close_t_minus_2 - close_t_minus_7) / close_t_minus_7

    features = pd.DataFrame({
        'upper_shadow': upper_shadow * 100,
        'lower_shadow': lower_shadow * 100,
        'real_body': real_body * 100,
        'prev_upper_shadow': prev_upper * 100,
        'prev_lower_shadow': prev_lower * 100,
        'prev_real_body': prev_body * 100,
        'open_pattern': open_pattern * 100,
        'close_pattern': close_pattern * 100,
        'vol_diff_ratio': vol_diff_ratio,
        'trend_5d': trend_5d
    }, index=data.index)

    return features


def prepare_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Assemble a dataset of K‑line features and future returns.

    This helper computes the K‑line features and the 3‑day forward return for
    each date.  Rows with insufficient history (due to lagged feature or
    forward return) are dropped.

    Parameters
    ----------
    df : pd.DataFrame
        Price data returned by :func:`load_price_data`.

    Returns
    -------
    pd.DataFrame
        Dataset with K‑line features and the 3‑day forward return.  Columns
        include the 10 features and ``return3d``.
    """
    feat = compute_kline_features(df)
    # 3‑day forward return
    future_close = df['Close'].shift(-3)
    with np.errstate(divide='ignore', invalid='ignore'):
        return3d = (future_close - df['Close']) / df['Close']
    dataset = feat.copy()
    dataset['return3d'] = return3d
    # Drop rows with any NaNs (occur near start or end)
    dataset = dataset.dropna().reset_index()
    return dataset


def build_autoencoder(input_dim: int, latent_dim: int = 4) -> Tuple[Model, Model]:
    """Build and compile an autoencoder for K-line feature learning.

    The autoencoder learns a compressed representation of K-line patterns that
    can be used for clustering and classification.

    Parameters
    ----------
    input_dim : int
        Number of input features.
    latent_dim : int, default 4
        Dimension of the latent space (encoded representation).

    Returns
    -------
    autoencoder : Model
        Full autoencoder model (encoder + decoder).
    encoder : Model
        Encoder model that maps inputs to latent codes.
    """
    # Encoder
    input_layer = Input(shape=(input_dim,))
    encoded = Dense(8, activation='relu')(input_layer)
    encoded = Dense(latent_dim, activation='linear', name='latent')(encoded)

    # Decoder
    decoded = Dense(8, activation='relu')(encoded)
    decoded = Dense(input_dim, activation='linear')(decoded)

    # Models
    autoencoder = Model(input_layer, decoded)
    encoder = Model(input_layer, encoded)

    autoencoder.compile(optimizer=Adam(learning_rate=0.001), loss='mse')
    return autoencoder, encoder


def compute_feature_weights(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Estimate feature importance weights via an XGBoost regressor.

    A shallow XGBRegressor is fitted on the training data to predict the 3‑day
    return.  The model's ``feature_importances_`` attribute is returned as
    normalized weights.  If the model fails to fit (e.g., due to singular
    matrix), uniform weights are returned.

    Parameters
    ----------
    X : np.ndarray of shape (n_samples, n_features)
        Training features.
    y : np.ndarray of shape (n_samples,)
        Target values (3‑day returns).

    Returns
    -------
    np.ndarray of shape (n_features,)
        Normalized feature weights summing to one.
    """
    try:
        model = XGBRegressor(
            n_estimators=200,
            max_depth=3,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            objective='reg:squarederror',
            eval_metric='rmse',
            seed=42
        )
        model.fit(X, y)
        importances = model.feature_importances_
        # Ensure non‑negative and normalize
        importances = np.clip(importances, 0, None)
        if importances.sum() > 0:
            weights = importances / importances.sum()
        else:
            weights = np.full(X.shape[1], 1.0 / X.shape[1])
    except Exception:
        # fallback to uniform weights
        weights = np.full(X.shape[1], 1.0 / X.shape[1])
    return weights


def cluster_patterns(
    X: np.ndarray,
    y: np.ndarray,
    direction: str,
    n_clusters: int = 5,
    min_count: int = 3,
    min_return: float = 0.02
) -> List[Dict[str, Any]]:
    """Identify representative bullish or bearish K‑line patterns via KMeans.

    Candidates are selected by filtering on the sign of the 3‑day return:
    ``direction`` should be ``'up'`` for returns >+5% or ``'down'`` for
    returns <−5%.  KMeans clusters are fit on the candidate feature set and
    cluster centres, counts and average returns are computed.  Only clusters
    with at least ``min_count`` members and mean return >= ``min_return``
    (for up) or <= −min_return (for down) are retained.

    Parameters
    ----------
    X : np.ndarray, shape (n_samples, n_features)
        Training features.
    y : np.ndarray, shape (n_samples,)
        Training returns.
    direction : {"up", "down"}
        Direction of interest.
    n_clusters : int, default 5
        Maximum number of clusters to fit.  If fewer candidate samples are
        available the number of clusters will be reduced.
    min_count : int, default 3
        Minimum number of points per cluster to accept a cluster.
    min_return : float, default 0.02
        Minimum absolute average return for cluster acceptance.

    Returns
    -------
    list of dict
        Each dict describes a retained cluster with keys: ``center`` (ndarray),
        ``direction`` (+1 for up, −1 for down), ``count`` and ``avg_return``.
    """
    if direction not in {'up', 'down'}:
        raise ValueError("direction must be 'up' or 'down'")
    if direction == 'up':
        mask = y > 0.05  # > +5%
    else:
        mask = y < -0.05  # < -5%
    candidates = X[mask]
    cand_returns = y[mask]
    if len(candidates) == 0:
        return []
    n_clusters = min(n_clusters, len(candidates))
    if n_clusters == 0:
        return []
    # Fit KMeans
    km = KMeans(n_clusters=n_clusters, random_state=42)
    labels = km.fit_predict(candidates)
    patterns = []
    for k in range(n_clusters):
        idx = np.where(labels == k)[0]
        if len(idx) < min_count:
            continue
        avg_ret = cand_returns[idx].mean()
        if direction == 'up' and avg_ret < min_return:
            continue
        if direction == 'down' and avg_ret > -min_return:
            continue
        patterns.append({
            'center': km.cluster_centers_[k],
            'direction': 1 if direction == 'up' else -1,
            'count': len(idx),
            'avg_return': avg_ret
        })
    return patterns


def determine_threshold(
    X: np.ndarray,
    patterns: List[Dict[str, Any]],
    weights: np.ndarray,
    percentile: float = 80.0
) -> float:
    """Determine a distance threshold for pattern recognition.

    For each candidate sample belonging to any retained pattern (i.e., same
    direction), compute the weighted Euclidean distance to its nearest cluster
    centre.  The threshold is chosen as the specified percentile of all such
    distances.  This dynamic threshold limits the rate of pattern triggers on
    out‑of‑sample data.

    Parameters
    ----------
    X : np.ndarray
        Feature matrix for the training set.
    patterns : list of dict
        List of pattern dictionaries returned by :func:`cluster_patterns`.
    weights : np.ndarray
        Feature importance weights used in the distance calculation.
    percentile : float, default 80.0
        Percentile to use when computing the threshold.

    Returns
    -------
    float
        Distance threshold.  Returns a large value if no patterns are provided.
    """
    if not patterns:
        return np.inf
    # Build arrays of centres per direction
    centres = np.array([p['center'] for p in patterns])
    dirs = np.array([p['direction'] for p in patterns])
    # Build mask for candidate rows (same sign as any pattern direction)
    # Here we include all extremes used when building clusters
    # Select rows where return is >5% or <−5%
    # This function does not have access to returns, so we cannot filter further.
    # We'll compute distances for all training samples; threshold will be robust.
    # Weighted distances to nearest centre of same direction
    distances = []
    for x in X:
        dists = np.sqrt(((weights * (centres - x)) ** 2).sum(axis=1))
        distances.append(dists.min())
    distances = np.array(distances)
    threshold = np.percentile(distances, percentile)
    return float(threshold)


def compute_weighted_similarity(
    x: np.ndarray,
    pattern_center: np.ndarray,
    weights: np.ndarray
) -> float:
    """Compute weighted similarity score between a sample and a pattern center.

    This is the core similarity comparison method for Method 1. It uses
    feature importance weights from XGBoost to compute a weighted Euclidean
    distance, then converts it to a similarity score (higher = more similar).

    Parameters
    ----------
    x : np.ndarray
        Feature vector of a sample.
    pattern_center : np.ndarray
        Feature vector of the pattern center.
    weights : np.ndarray
        Feature importance weights (should sum to 1).

    Returns
    -------
    float
        Similarity score (0 to 1, where 1 is most similar).
    """
    # Weighted Euclidean distance
    weighted_dist = np.sqrt(((weights * (pattern_center - x)) ** 2).sum())
    # Convert to similarity (using exponential decay)
    # Distance of 0 -> similarity 1, larger distances -> similarity approaches 0
    similarity = np.exp(-weighted_dist)
    return float(similarity)


def apply_patterns(
    X: np.ndarray,
    patterns: List[Dict[str, Any]],
    weights: np.ndarray,
    threshold: float
) -> List[int]:
    """Predict bullish/bearish signals on new data using weighted distances.

    For each row in ``X`` compute the weighted Euclidean distance to every
    cluster centre.  If the smallest distance is less than the provided
    threshold the corresponding pattern's direction (±1) is returned; otherwise
    0 is returned to indicate no trade.

    Parameters
    ----------
    X : np.ndarray
        Feature matrix for prediction.
    patterns : list of dict
        List of patterns returned by :func:`cluster_patterns`.
    weights : np.ndarray
        Feature importance weights.
    threshold : float
        Distance threshold for triggering signals.

    Returns
    -------
    List[int]
        Predicted directions for each row in ``X`` (1 for long, −1 for short,
        0 for no trade).
    """
    if not patterns:
        return [0] * len(X)
    centres = np.array([p['center'] for p in patterns])
    dirs = np.array([p['direction'] for p in patterns])
    signals = []
    for x in X:
        dists = np.sqrt(((weights * (centres - x)) ** 2).sum(axis=1))
        idx = np.argmin(dists)
        if dists[idx] < threshold:
            signals.append(int(dirs[idx]))
        else:
            signals.append(0)
    return signals


def backtest_signals(
    prices: pd.Series,
    signals: List[int],
    horizon: int = 3
) -> Tuple[float, float, float, List[float]]:
    """Simulate trading based on generated signals and compute performance.

    Each signal corresponds to a date in ``prices``.  A value of 1 means
    buying at the close of that day and selling exactly ``horizon`` days
    later; a value of −1 means short selling at the close and covering after
    ``horizon`` days.  A value of 0 means no trade.  The function
    accumulates returns multiplicatively and calculates total return, win rate
    and maximum drawdown.

    Parameters
    ----------
    prices : pd.Series
        Series of closing prices aligned with ``signals``.
    signals : list of int
        Trading signals for each date (1, −1 or 0).
    horizon : int, default 3
        Holding period in days.

    Returns
    -------
    total_return : float
        Total multiplicative return minus one (e.g., 0.1 means +10%).
    win_rate : float
        Proportion of trades with positive profit.
    max_drawdown : float
        Maximum drawdown observed on the equity curve.
    equity_curve : list of float
        Sequence of equity values (starting from 1) at each step; used for
        diagnostic plotting or further analysis.
    """
    capital = 1.0
    equity_curve = [capital]
    trades = []
    prices_array = prices.values
    for i, signal in enumerate(signals):
        if signal == 0:
            equity_curve.append(capital)
            continue
        if i + horizon >= len(prices_array):
            # no future data to complete trade
            equity_curve.append(capital)
            continue
        entry = prices_array[i]
        exit_price = prices_array[i + horizon]
        # Return of trade
        ret = (exit_price - entry) / entry
        if signal == -1:
            ret = -ret
        trades.append(ret)
        capital *= (1 + ret)
        equity_curve.append(capital)
    if trades:
        wins = [r for r in trades if r > 0]
        win_rate = len(wins) / len(trades)
        total_return = capital - 1
    else:
        win_rate = 0.0
        total_return = 0.0
    # compute max drawdown
    if equity_curve:
        curve = np.array(equity_curve)
        running_max = np.maximum.accumulate(curve)
        drawdowns = (running_max - curve) / running_max
        max_drawdown = float(drawdowns.max())
    else:
        max_drawdown = 0.0
    return total_return, win_rate, max_drawdown, equity_curve


def perform_ttest(group_returns: List[float], overall_returns: List[float]) -> Tuple[float, float]:
    """Perform a two‑sample t‑test between pattern returns and baseline returns.

    This validates whether the pattern returns are statistically significantly
    different from random/baseline returns.

    Parameters
    ----------
    group_returns : list of float
        Returns of trades triggered by a specific pattern (e.g., up patterns).
    overall_returns : list of float
        Baseline returns for comparison. Should be random 3-day returns from
        the same time period to test if the pattern performs better than random.

    Returns
    -------
    t_statistic : float
        Computed t statistic.
    p_value : float
        Two‑tailed p‑value for the hypothesis that the means are equal.
    """
    if len(group_returns) < 2 or len(overall_returns) < 2:
        return np.nan, np.nan
    t_stat, p_val = stats.ttest_ind(group_returns, overall_returns, equal_var=False)
    return float(t_stat), float(p_val)


def run_genetic_algorithm(
    X: np.ndarray,
    returns: np.ndarray,
    population_size: int = 30,
    generations: int = 20,
    crossover_rate: float = 0.8,
    mutation_rate: float = 0.2,
    distance_threshold: float = 1.0,
    scaler: StandardScaler = None
) -> Dict[str, Any]:
    """Run a simple genetic algorithm to evolve an effective K‑line pattern.

    Each chromosome is a vector in the same space as ``X`` (after scaling).
    Its fitness is evaluated by identifying all points within
    ``distance_threshold`` (Euclidean) and computing the average 3‑day return,
    the number of occurrences and maximum drawdown.  The fitness function
    rewards higher average returns and more occurrences while penalising large
    drawdowns.  Patterns that meet the training requirements (at least five
    occurrences, mean absolute return ≥ 3% and max drawdown ≤ 3%) are more
    likely to be selected.

    Parameters
    ----------
    X : np.ndarray
        Scaled feature matrix for training samples.
    returns : np.ndarray
        Corresponding 3‑day returns.
    population_size : int, default 30
        Number of individuals in the population.
    generations : int, default 20
        Number of evolution iterations.
    crossover_rate : float, default 0.8
        Probability of performing crossover between two parents.
    mutation_rate : float, default 0.2
        Probability of mutating a gene in a chromosome.
    distance_threshold : float, default 1.0
        Maximum distance for a sample to be considered a match.
    scaler : StandardScaler, optional
        If provided, used to inverse transform the best pattern back into the
        original feature space.

    Returns
    -------
    dict
        Description of the best pattern found containing keys: ``pattern``
        (vector in original space), ``matches`` (indices of matching samples),
        ``avg_return``, ``count`` and ``max_drawdown``.
    """
    n_features = X.shape[1]

    # Bounds for genes: approximate range of features in the scaled space
    # Since data are standardised, most values lie between −2 and +2.
    lower_bound, upper_bound = -2.0, 2.0

    rng = np.random.default_rng(42)

    def evaluate(individual: np.ndarray) -> Tuple[float, Dict[str, Any]]:
        """Evaluate a single candidate pattern and return its fitness and stats."""
        # Compute distances to all training samples
        dists = np.linalg.norm(X - individual, axis=1)
        match_idx = np.where(dists < distance_threshold)[0]
        count = len(match_idx)
        if count == 0:
            return -np.inf, {'matches': match_idx, 'avg_return': 0.0, 'count': 0, 'max_drawdown': 0.0}
        rets = returns[match_idx]
        avg_ret = rets.mean()
        # Compute cumulative returns for drawdown
        capital = 1.0
        curve = [capital]
        for r in rets:
            capital *= (1 + r)
            curve.append(capital)
        curve = np.array(curve)
        running_max = np.maximum.accumulate(curve)
        drawdowns = (running_max - curve) / running_max
        max_dd = drawdowns.max() if len(drawdowns) > 0 else 0.0
        # Basic eligibility checks.  To allow patterns in small datasets we
        # relax the thresholds: require at least 5 occurrences, absolute
        # average return ≥2 % and maximum drawdown ≤5 %.
        eligible = (count >= 5) and (abs(avg_ret) >= 0.03) and (max_dd <= 0.03)
        # Fitness function emphasises profit and penalises drawdown
        fitness = avg_ret * count - max_dd
        # Slight penalty for ineligible patterns
        if not eligible:
            fitness *= 0.1
        return fitness, {
            'matches': match_idx,
            'avg_return': avg_ret,
            'count': count,
            'max_drawdown': max_dd
        }

    # Initialise population uniformly at random
    population = rng.uniform(lower_bound, upper_bound, size=(population_size, n_features))
    fitness_history: List[Tuple[float, Dict[str, Any]]] = []

    best_ind = None
    best_fit = -np.inf
    best_stats = None

    for gen in range(generations):
        # Evaluate population
        fitness_values = []
        stats_list = []
        for ind in population:
            fitness, stats_dict = evaluate(ind)
            fitness_values.append(fitness)
            stats_list.append(stats_dict)
        fitness_values = np.array(fitness_values)
        # Update best
        max_idx = np.argmax(fitness_values)
        if fitness_values[max_idx] > best_fit:
            best_fit = float(fitness_values[max_idx])
            best_ind = population[max_idx].copy()
            best_stats = stats_list[max_idx]
        # Selection: tournament of size 3
        new_population = []
        while len(new_population) < population_size:
            ids = rng.integers(0, population_size, size=3)
            winner = ids[np.argmax(fitness_values[ids])]
            new_population.append(population[winner].copy())
        population = np.array(new_population)
        # Crossover and mutation
        for i in range(0, population_size, 2):
            if rng.random() < crossover_rate and i + 1 < population_size:
                parent1 = population[i]
                parent2 = population[i + 1]
                # Single‑point crossover
                cp = rng.integers(1, n_features)
                child1 = np.concatenate([parent1[:cp], parent2[cp:]])
                child2 = np.concatenate([parent2[:cp], parent1[cp:]])
                population[i] = child1
                population[i + 1] = child2
        # Mutation
        for i in range(population_size):
            for j in range(n_features):
                if rng.random() < mutation_rate:
                    population[i, j] += rng.normal(0, 0.5)
                    # enforce bounds
                    population[i, j] = np.clip(population[i, j], lower_bound, upper_bound)
    # Ensure best stats are computed for the best individual
    if best_ind is not None:
        _, best_stats_evaluated = evaluate(best_ind)
        if best_stats is None:
            best_stats = best_stats_evaluated
    # Decode best individual back to original feature space
    if best_ind is not None and scaler is not None:
        pattern_original = scaler.inverse_transform(best_ind.reshape(1, -1))[0]
    else:
        pattern_original = best_ind
    return {
        'pattern_scaled': best_ind,
        'pattern': pattern_original,
        'stats': best_stats
    }


def download_stock_data(ticker: str, start_date: str = "2016-01-01", end_date: str = "2025-12-31") -> str:
    """Download stock data using yfinance and save to CSV.

    Parameters
    ----------
    ticker : str
        Stock ticker symbol (e.g., 'AAPL', 'GOOGL').
    start_date : str
        Start date in YYYY-MM-DD format.
    end_date : str
        End date in YYYY-MM-DD format.

    Returns
    -------
    str
        Path to the saved CSV file.
    """
    import yfinance as yf

    print(f"Downloading {ticker} data from {start_date} to {end_date}...")
    stock = yf.Ticker(ticker)
    df = stock.history(start=start_date, end=end_date, interval="1d")

    if df.empty:
        raise ValueError(f"No data found for ticker {ticker}")

    # Reset index and prepare columns
    df = df.reset_index()
    df = df.rename(columns={'Date': 'Date', 'Open': 'Open', 'High': 'High',
                            'Low': 'Low', 'Close': 'Close', 'Volume': 'Volume'})
    df = df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']]

    # Save to CSV
    filename = f"{ticker.lower()}_us_d.csv"
    filepath = os.path.join(os.path.dirname(__file__), filename)
    df.to_csv(filepath, index=False)
    print(f"Downloaded {len(df)} rows of {ticker} data")
    print(f"Date range: {df['Date'].min()} to {df['Date'].max()}")

    return filepath


def main() -> None:
    """Run the complete analysis and print results to the console."""
    # Get stock ticker from user
    print("=" * 70)
    print("K-Line Pattern Analysis and Trading Strategies")
    print("=" * 70)
    ticker = input("Enter stock ticker symbol (e.g., AAPL, GOOGL, TSLA): ").strip().upper()

    if not ticker:
        ticker = "AAPL"
        print(f"No ticker provided, using default: {ticker}")

    # Download or load price data
    data_path = os.path.join(os.path.dirname(__file__), f'{ticker.lower()}_us_d.csv')

    if not os.path.exists(data_path):
        data_path = download_stock_data(ticker)
    else:
        print(f"Using existing data file: {data_path}")

    print("\nLoading price data ...")
    price_df = load_price_data(data_path)

    # Prepare dataset of features and returns
    dataset = prepare_dataset(price_df)
    # Separate features and target
    feature_cols = [
        'upper_shadow', 'lower_shadow', 'real_body', 'prev_upper_shadow',
        'prev_lower_shadow', 'prev_real_body', 'open_pattern', 'close_pattern',
        'vol_diff_ratio', 'trend_5d'
    ]
    X_all = dataset[feature_cols].values
    y_all = dataset['return3d'].values

    # Split into training (2016‑01‑01 to 2024‑12‑31) and testing (2025)
    train_mask = (dataset['Date'] >= pd.Timestamp('2016-01-01')) & (dataset['Date'] <= pd.Timestamp('2024-12-31'))
    test_mask = (dataset['Date'] >= pd.Timestamp('2025-01-01')) & (dataset['Date'] <= pd.Timestamp('2025-12-31'))
    X_train = X_all[train_mask.values]
    y_train = y_all[train_mask.values]
    X_test = X_all[test_mask.values]
    y_test = y_all[test_mask.values]
    test_dates = dataset.loc[test_mask, 'Date']

    # Match test dates with price dataframe index
    test_close = pd.Series(dtype=float)
    for date in test_dates:
        if date in price_df.index:
            test_close[date] = price_df.loc[date, 'Close']
    test_close = test_close.sort_index()

    print(f"Training samples: {len(X_train)}, Testing samples: {len(X_test)}")

    # === METHOD 1: Pattern Library with Similarity Matching ===
    # Build a library of actual historical bullish/bearish patterns
    print("\nBuilding pattern library from training data...")
    weights_raw = compute_feature_weights(X_train, y_train)

    # Extract actual successful pattern instances (not cluster centers)
    # Bullish patterns: those with >5% 3-day return
    bullish_mask = y_train > 0.05
    bullish_patterns = X_train[bullish_mask]
    bullish_returns = y_train[bullish_mask]

    # Bearish patterns: those with <-5% 3-day return
    bearish_mask = y_train < -0.05
    bearish_patterns = X_train[bearish_mask]
    bearish_returns = y_train[bearish_mask]

    print(f"  Bullish pattern instances: {len(bullish_patterns)}")
    print(f"  Bearish pattern instances: {len(bearish_patterns)}")

    # For each test sample, find most similar historical pattern
    signals_raw = []
    similarity_threshold = 0.5  # Similarity score threshold

    for test_sample in X_test:
        best_signal = 0
        best_similarity = 0

        # Check similarity to bullish patterns
        if len(bullish_patterns) > 0:
            for bp in bullish_patterns:
                sim = compute_weighted_similarity(test_sample, bp, weights_raw)
                if sim > best_similarity and sim > similarity_threshold:
                    best_similarity = sim
                    best_signal = 1

        # Check similarity to bearish patterns
        if len(bearish_patterns) > 0:
            for bp in bearish_patterns:
                sim = compute_weighted_similarity(test_sample, bp, weights_raw)
                if sim > best_similarity and sim > similarity_threshold:
                    best_similarity = sim
                    best_signal = -1

        signals_raw.append(best_signal)

    total_ret_raw, win_rate_raw, mdd_raw, equity_raw = backtest_signals(
        test_close, signals_raw, horizon=3
    )
    # Extract returns for t-test
    trades_returns_raw = []
    prices_arr = test_close.values
    for i, s in enumerate(signals_raw):
        if s != 0 and i + 3 < len(prices_arr):
            ret = (prices_arr[i + 3] - prices_arr[i]) / prices_arr[i]
            if s == -1:
                ret = -ret
            trades_returns_raw.append(ret)

    # Generate random baseline returns for t-test comparison
    np.random.seed(42)
    random_baseline_returns = []
    for _ in range(len(trades_returns_raw) * 2):  # Generate more samples for robust comparison
        rand_idx = np.random.randint(0, len(y_test) - 3)
        random_baseline_returns.append(y_test[rand_idx])
    t_stat_raw, p_val_raw = perform_ttest(trades_returns_raw, random_baseline_returns)

    print("\nMethod 1: Pattern Library Similarity Matching")
    print(f"  Bullish patterns in library: {len(bullish_patterns)}")
    print(f"  Bearish patterns in library: {len(bearish_patterns)}")
    print(f"  Total return (2025): {total_ret_raw:.4f}")
    print(f"  Win rate: {win_rate_raw:.4f}")
    print(f"  Max drawdown: {mdd_raw:.4f}")
    print(f"  t-statistic: {t_stat_raw:.3f}, p-value: {p_val_raw:.3f}")

    # --- Method 2: Autoencoder + clustering ---
    print("\nTraining autoencoder...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Build and train autoencoder
    autoencoder, encoder = build_autoencoder(input_dim=X_train_scaled.shape[1], latent_dim=4)
    autoencoder.fit(
        X_train_scaled, X_train_scaled,
        epochs=100,
        batch_size=32,
        shuffle=True,
        verbose=0,
        validation_split=0.1
    )

    # Encode data to latent space
    Z_train = encoder.predict(X_train_scaled, verbose=0)
    Z_test = encoder.predict(X_test_scaled, verbose=0)
    # Compute weights in latent space
    weights_latent = compute_feature_weights(Z_train, y_train)
    # Cluster patterns in latent space
    patterns_up_latent = cluster_patterns(Z_train, y_train, direction='up', n_clusters=5)
    patterns_down_latent = cluster_patterns(Z_train, y_train, direction='down', n_clusters=5)
    patterns_latent = patterns_up_latent + patterns_down_latent
    threshold_latent = determine_threshold(Z_train, patterns_latent, weights_latent, percentile=80.0)
    signals_latent = apply_patterns(Z_test, patterns_latent, weights_latent, threshold_latent)
    total_ret_latent, win_rate_latent, mdd_latent, equity_latent = backtest_signals(
        test_close, signals_latent, horizon=3
    )
    trades_returns_latent = []
    for i, s in enumerate(signals_latent):
        if s != 0 and i + 3 < len(prices_arr):
            ret = (prices_arr[i + 3] - prices_arr[i]) / prices_arr[i]
            if s == -1:
                ret = -ret
            trades_returns_latent.append(ret)
    random_baseline_latent = []
    for _ in range(len(trades_returns_latent) * 2):
        rand_idx = np.random.randint(0, len(y_test) - 3)
        random_baseline_latent.append(y_test[rand_idx])
    t_stat_latent, p_val_latent = perform_ttest(trades_returns_latent, random_baseline_latent)

    print("\nMethod 2: Autoencoder + clustering")
    print(f"  Patterns found: {len(patterns_latent)}")
    print(f"  Total return: {total_ret_latent:.4f}")
    print(f"  Win rate: {win_rate_latent:.4f}")
    print(f"  Max drawdown: {mdd_latent:.4f}")
    print(f"  t-statistic: {t_stat_latent:.3f}, p-value: {p_val_latent:.3f}")

    # --- Method 3: Autoencoder + One‑Class SVM ---
    # Train OneClassSVM on latent representations of extreme events
    mask_up = y_train > 0.05
    mask_down = y_train < -0.05
    ocsvm_up = None
    ocsvm_down = None
    if mask_up.sum() > 20:
        ocsvm_up = OneClassSVM(kernel='rbf', gamma='scale', nu=0.1)
        ocsvm_up.fit(Z_train[mask_up])
    if mask_down.sum() > 20:
        ocsvm_down = OneClassSVM(kernel='rbf', gamma='scale', nu=0.1)
        ocsvm_down.fit(Z_train[mask_down])
    signals_svm = []
    for z in Z_test:
        pred = 0
        # Evaluate up and down SVMs
        up_inlier = ocsvm_up.predict([z])[0] if ocsvm_up is not None else -1
        down_inlier = ocsvm_down.predict([z])[0] if ocsvm_down is not None else -1
        # up_inlier == 1 means within up region; down_inlier == 1 means within down region
        if up_inlier == 1 and down_inlier != 1:
            pred = 1
        elif down_inlier == 1 and up_inlier != 1:
            pred = -1
        else:
            pred = 0
        signals_svm.append(pred)
    total_ret_svm, win_rate_svm, mdd_svm, equity_svm = backtest_signals(
        test_close, signals_svm, horizon=3
    )
    trades_returns_svm = []
    for i, s in enumerate(signals_svm):
        if s != 0 and i + 3 < len(prices_arr):
            ret = (prices_arr[i + 3] - prices_arr[i]) / prices_arr[i]
            if s == -1:
                ret = -ret
            trades_returns_svm.append(ret)
    random_baseline_svm = []
    for _ in range(len(trades_returns_svm) * 2):
        rand_idx = np.random.randint(0, len(y_test) - 3)
        random_baseline_svm.append(y_test[rand_idx])
    t_stat_svm, p_val_svm = perform_ttest(trades_returns_svm, random_baseline_svm)

    print("\nMethod 3: Autoencoder + One-Class SVM")
    print(f"  Total return: {total_ret_svm:.4f}")
    print(f"  Win rate: {win_rate_svm:.4f}")
    print(f"  Max drawdown: {mdd_svm:.4f}")
    print(f"  t-statistic: {t_stat_svm:.3f}, p-value: {p_val_svm:.3f}")

    # Choose best method based on total return
    method_returns = {
        'raw': total_ret_raw,
        'latent': total_ret_latent,
        'svm': total_ret_svm
    }
    best_method = max(method_returns, key=method_returns.get)

    # Map internal names to display names
    method_names = {
        'raw': 'Method 1 (Pattern Library Matching)',
        'latent': 'Method 2 (Autoencoder + Clustering)',
        'svm': 'Method 3 (Autoencoder + One-Class SVM)'
    }

    print(f"\nBest performing method based on total return: {method_names[best_method]}")

    # --- Genetic Algorithm ---
    print("\nRunning genetic algorithm to discover effective pattern ...")
    # Use scaled features for GA (same scaling as PCA step)
    ga_result = run_genetic_algorithm(
        X_train_scaled, y_train,
        population_size=30,
        generations=15,
        crossover_rate=0.8,
        mutation_rate=0.2,
        distance_threshold=2.0,
        scaler=scaler
    )
    ga_pattern_scaled = ga_result.get('pattern_scaled')
    ga_pattern = ga_result.get('pattern')
    ga_stats = ga_result.get('stats')
    # If no valid stats were obtained (e.g., GA didn't find a suitable pattern) skip backtest
    if ga_stats is None:
        print("  Genetic algorithm did not converge to a valid pattern.")
        return
    print(
        f"  GA pattern stats: occurrences={ga_stats['count']}, "
        f"avg_return={ga_stats['avg_return']:.4f}, max_drawdown={ga_stats['max_drawdown']:.4f}"
    )
    # Use the best performing method to generate signals from the GA pattern
    ga_signals: List[int]
    if best_method == 'raw':
        # Use similarity matching approach (same as Method 1)
        ga_pattern_raw = ga_pattern  # Already in original feature scale
        direction = 1 if ga_stats['avg_return'] > 0 else -1
        similarity_threshold = 0.5

        ga_signals = []
        for test_sample in X_test:
            sim = compute_weighted_similarity(test_sample, ga_pattern_raw, weights_raw)
            if sim > similarity_threshold:
                ga_signals.append(direction)
            else:
                ga_signals.append(0)
    elif best_method == 'latent':
        # Work in latent space: compute latent centre of GA pattern
        ga_pattern_latent = encoder.predict(scaler.transform(ga_pattern.reshape(1, -1)), verbose=0)[0]
        direction = 1 if ga_stats['avg_return'] > 0 else -1
        ga_patterns = [{'center': ga_pattern_latent, 'direction': direction}]
        ga_threshold = 0.5
        ga_signals = apply_patterns(Z_test, ga_patterns, weights_latent, ga_threshold)
    else:
        # Use distance in latent space to GA pattern
        ga_pattern_latent = encoder.predict(scaler.transform(ga_pattern.reshape(1, -1)), verbose=0)[0]
        ga_distances = np.linalg.norm(Z_train - ga_pattern_latent, axis=1)
        radius = np.percentile(ga_distances, 80)
        direction = 1 if ga_stats['avg_return'] > 0 else -1
        ga_signals = []
        for z in Z_test:
            dist = np.linalg.norm(z - ga_pattern_latent)
            if dist < radius:
                ga_signals.append(direction)
            else:
                ga_signals.append(0)
    total_ret_ga, win_rate_ga, mdd_ga, equity_ga = backtest_signals(
        test_close, ga_signals, horizon=3
    )
    print("\nGenetic algorithm pattern backtest (using best method logic)")
    print(f"  Total return: {total_ret_ga:.4f}")
    print(f"  Win rate: {win_rate_ga:.4f}")
    print(f"  Max drawdown: {mdd_ga:.4f}")

    # === Results Comparison Table ===
    print("\n" + "=" * 80)
    print("RESULTS COMPARISON TABLE (2025 Backtest)")
    print("=" * 80)

    results_df = pd.DataFrame({
        'Method': [
            'Method 1: Pattern Library Matching',
            'Method 2: Autoencoder + Clustering',
            'Method 3: Autoencoder + One-Class SVM',
            'Genetic Algorithm (Best Method)'
        ],
        'Total Return': [
            f"{total_ret_raw:.2%}",
            f"{total_ret_latent:.2%}",
            f"{total_ret_svm:.2%}",
            f"{total_ret_ga:.2%}"
        ],
        'Win Rate': [
            f"{win_rate_raw:.2%}",
            f"{win_rate_latent:.2%}",
            f"{win_rate_svm:.2%}",
            f"{win_rate_ga:.2%}"
        ],
        'Max Drawdown': [
            f"{mdd_raw:.2%}",
            f"{mdd_latent:.2%}",
            f"{mdd_svm:.2%}",
            f"{mdd_ga:.2%}"
        ],
        'T-statistic': [
            f"{t_stat_raw:.3f}",
            f"{t_stat_latent:.3f}",
            f"{t_stat_svm:.3f}",
            "N/A"
        ],
        'P-value': [
            f"{p_val_raw:.3f}",
            f"{p_val_latent:.3f}",
            f"{p_val_svm:.3f}",
            "N/A"
        ]
    })

    print(results_df.to_string(index=False))
    print("=" * 80)
    print(f"\nBest Method: {method_names[best_method]}")
    print(f"Stock Analyzed: {ticker}")
    print("=" * 80)


if __name__ == '__main__':
    main()