"""
Data Preprocessing Pipeline for Hardcover Dataset
Implements techniques from course materials:
- Handling missing values
- Outlier detection and handling
- Feature engineering
- Data normalization
- Categorical encoding
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler
from sklearn.impute import KNNImputer
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns


class HardcoverDataPreprocessor:
    def __init__(self, csv_file='hardcover_full_dataset.csv'):
        """Initialize preprocessor with data from CSV or database"""
        print("=" * 70)
        print("HARDCOVER DATA PREPROCESSING PIPELINE")
        print("=" * 70)

        # Load data
        self.df_original = pd.read_csv(csv_file)
        self.df = self.df_original.copy()

        print(f"\nLoaded {len(self.df)} books")
        print(f"Columns: {list(self.df.columns)}")

    def exploratory_analysis(self):
        """Initial data exploration"""
        print("\n" + "=" * 70)
        print("1. EXPLORATORY DATA ANALYSIS")
        print("=" * 70)

        print("\n--- Dataset Info ---")
        print(self.df.info())

        print("\n--- Basic Statistics ---")
        print(self.df.describe())

        print("\n--- Missing Values ---")
        missing = self.df.isnull().sum()
        missing_pct = (missing / len(self.df) * 100).round(2)
        missing_df = pd.DataFrame({
            'Missing Count': missing,
            'Percentage': missing_pct
        })
        print(missing_df[missing_df['Missing Count'] > 0])

        print("\n--- Duplicates ---")
        duplicates = self.df.duplicated(subset=['id']).sum()
        print(f"Duplicate books (by ID): {duplicates}")

        return missing_df

    def handle_missing_values(self):
        """Handle missing data using multiple strategies"""
        print("\n" + "=" * 70)
        print("2. HANDLING MISSING VALUES")
        print("=" * 70)

        # Strategy 1: Remove rows with too many missing values
        missing_threshold = 0.5
        missing_pct = self.df.isnull().sum(axis=1) / len(self.df.columns)
        rows_to_drop = missing_pct > missing_threshold
        print(f"\nRows with >{missing_threshold*100}% missing: {rows_to_drop.sum()}")
        self.df = self.df[~rows_to_drop]

        # Strategy 2: Fill missing pages with median (by decade)
        if 'pages' in self.df.columns and self.df['pages'].isnull().any():
            print("\n--- Imputing missing 'pages' ---")
            print(f"Missing pages before: {self.df['pages'].isnull().sum()}")

            # Group by decade and fill with median
            self.df['decade'] = (self.df['release_year'] // 10) * 10
            self.df['pages'] = self.df.groupby('decade')['pages'].transform(
                lambda x: x.fillna(x.median())
            )

            # Fill any remaining with overall median
            self.df['pages'].fillna(self.df['pages'].median(), inplace=True)
            print(f"Missing pages after: {self.df['pages'].isnull().sum()}")

        # Strategy 3: Fill missing ratings with median (conservative approach)
        if 'rating' in self.df.columns and self.df['rating'].isnull().any():
            print("\n--- Imputing missing 'rating' ---")
            print(f"Missing ratings before: {self.df['rating'].isnull().sum()}")
            self.df['rating'].fillna(self.df['rating'].median(), inplace=True)
            print(f"Missing ratings after: {self.df['rating'].isnull().sum()}")

        # Strategy 4: Fill missing ratings_count with 0 (means no ratings yet)
        if 'ratings_count' in self.df.columns:
            self.df['ratings_count'].fillna(0, inplace=True)

        # Strategy 5: Fill missing users_count with 0
        if 'users_count' in self.df.columns:
            self.df['users_count'].fillna(0, inplace=True)

        print(f"\n[OK] Dataset size after handling missing values: {len(self.df)} books")

    def detect_and_handle_outliers(self):
        """Detect and handle outliers using IQR and Z-score methods"""
        print("\n" + "=" * 70)
        print("3. OUTLIER DETECTION AND HANDLING")
        print("=" * 70)

        numeric_cols = ['pages', 'rating', 'ratings_count', 'users_count', 'release_year']

        for col in numeric_cols:
            if col not in self.df.columns:
                continue

            print(f"\n--- Analyzing '{col}' ---")

            # Method 1: IQR (Interquartile Range)
            Q1 = self.df[col].quantile(0.25)
            Q3 = self.df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 3 * IQR  # Using 3*IQR for extreme outliers
            upper_bound = Q3 + 3 * IQR

            outliers_iqr = ((self.df[col] < lower_bound) | (self.df[col] > upper_bound)).sum()
            print(f"IQR outliers: {outliers_iqr}")
            print(f"  Range: [{lower_bound:.2f}, {upper_bound:.2f}]")

            # Method 2: Z-score (for normally distributed data)
            if len(self.df[col].dropna()) > 0:
                z_scores = np.abs(stats.zscore(self.df[col].dropna()))
                outliers_zscore = (z_scores > 3).sum()
                print(f"Z-score outliers (>3): {outliers_zscore}")

            # Strategy: Winsorization (cap extreme values instead of removing)
            # Only for pages and users_count
            if col in ['pages', 'users_count']:
                percentile_99 = self.df[col].quantile(0.99)
                percentile_01 = self.df[col].quantile(0.01)

                outliers_capped = ((self.df[col] > percentile_99) | (self.df[col] < percentile_01)).sum()
                print(f"Values to cap (1st-99th percentile): {outliers_capped}")

                # Cap values
                self.df[col] = self.df[col].clip(lower=percentile_01, upper=percentile_99)

    def feature_engineering(self):
        """Create new features from existing data"""
        print("\n" + "=" * 70)
        print("4. FEATURE ENGINEERING")
        print("=" * 70)

        # Feature 1: Book age (years since publication)
        current_year = 2024
        self.df['book_age'] = current_year - self.df['release_year']
        print(f"\n[+] Created 'book_age' feature")

        # Feature 2: Rating category
        self.df['rating_category'] = pd.cut(
            self.df['rating'],
            bins=[0, 3.0, 3.5, 4.0, 4.5, 5.0],
            labels=['Poor', 'Average', 'Good', 'Very Good', 'Excellent']
        )
        print(f"[+] Created 'rating_category' feature")

        # Feature 3: Book length category
        self.df['length_category'] = pd.cut(
            self.df['pages'],
            bins=[0, 150, 300, 500, 1000, 10000],
            labels=['Very Short', 'Short', 'Medium', 'Long', 'Epic']
        )
        print(f"[+] Created 'length_category' feature")

        # Feature 4: Popularity score (normalized combination of users and ratings)
        if 'users_count' in self.df.columns and 'ratings_count' in self.df.columns:
            self.df['popularity_score'] = (
                0.6 * (self.df['users_count'] / self.df['users_count'].max()) +
                0.4 * (self.df['ratings_count'] / self.df['ratings_count'].max())
            )
            print(f"[+] Created 'popularity_score' feature")

        # Feature 5: Quality score (rating weighted by number of ratings)
        if 'rating' in self.df.columns and 'ratings_count' in self.df.columns:
            # Books with more ratings are more reliable
            min_ratings = 10
            self.df['quality_score'] = self.df.apply(
                lambda row: row['rating'] * (min(row['ratings_count'], 100) / 100)
                if row['ratings_count'] > 0 else 0,
                axis=1
            )
            print(f"[+] Created 'quality_score' feature")

        # Feature 6: Era classification
        def classify_era(year):
            if year < 1900:
                return 'Classic'
            elif year < 1950:
                return 'Early Modern'
            elif year < 1980:
                return 'Mid-Century'
            elif year < 2000:
                return 'Late 20th Century'
            elif year < 2010:
                return '2000s'
            elif year < 2020:
                return '2010s'
            else:
                return '2020s'

        self.df['era'] = self.df['release_year'].apply(classify_era)
        print(f"[+] Created 'era' feature")

        # Feature 7: Is highly rated (>= 4.0)
        self.df['is_highly_rated'] = (self.df['rating'] >= 4.0).astype(int)
        print(f"[+] Created 'is_highly_rated' feature")

        # Feature 8: Author count (from authors column)
        if 'authors' in self.df.columns:
            self.df['author_count'] = self.df['authors'].str.count(',') + 1
            self.df.loc[self.df['authors'].isna(), 'author_count'] = 0
            print(f"[+] Created 'author_count' feature")

        print(f"\n[OK] Total features: {len(self.df.columns)}")

    def normalize_features(self):
        """Normalize numerical features using different scalers"""
        print("\n" + "=" * 70)
        print("5. FEATURE SCALING/NORMALIZATION")
        print("=" * 70)

        # Features to normalize
        features_to_scale = ['pages', 'rating', 'ratings_count', 'users_count',
                             'book_age', 'popularity_score', 'quality_score']

        features_to_scale = [f for f in features_to_scale if f in self.df.columns]

        # Method 1: StandardScaler (Z-score normalization)
        print("\n--- StandardScaler (mean=0, std=1) ---")
        scaler_standard = StandardScaler()
        for col in features_to_scale:
            self.df[f'{col}_standard'] = scaler_standard.fit_transform(
                self.df[[col]]
            )
        print(f"[+] Created {len(features_to_scale)} standard-scaled features")

        # Method 2: MinMaxScaler (0-1 range)
        print("\n--- MinMaxScaler (range 0-1) ---")
        scaler_minmax = MinMaxScaler()
        for col in features_to_scale:
            self.df[f'{col}_minmax'] = scaler_minmax.fit_transform(
                self.df[[col]]
            )
        print(f"[+] Created {len(features_to_scale)} min-max scaled features")

        # Method 3: RobustScaler (resistant to outliers)
        print("\n--- RobustScaler (median & IQR based) ---")
        scaler_robust = RobustScaler()
        for col in features_to_scale:
            self.df[f'{col}_robust'] = scaler_robust.fit_transform(
                self.df[[col]]
            )
        print(f"[+] Created {len(features_to_scale)} robust-scaled features")

    def save_processed_data(self, filename='hardcover_processed.csv'):
        """Save preprocessed data"""
        print("\n" + "=" * 70)
        print("6. SAVING PROCESSED DATA")
        print("=" * 70)

        self.df.to_csv(filename, index=False, encoding='utf-8')
        print(f"\n[OK] Saved processed data to: {filename}")
        print(f"Total records: {len(self.df)}")
        print(f"Total features: {len(self.df.columns)}")

        # Save summary statistics
        summary_file = filename.replace('.csv', '_summary.txt')
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("HARDCOVER DATASET - PREPROCESSING SUMMARY\n")
            f.write("=" * 70 + "\n\n")
            f.write(f"Total Books: {len(self.df)}\n")
            f.write(f"Total Features: {len(self.df.columns)}\n\n")
            f.write("Column List:\n")
            for col in self.df.columns:
                f.write(f"  - {col}\n")
            f.write("\n" + "=" * 70 + "\n")
            f.write("Basic Statistics:\n\n")
            f.write(self.df.describe().to_string())

        print(f"[OK] Saved summary to: {summary_file}")

        return self.df

    def run_full_pipeline(self):
        """Run complete preprocessing pipeline"""
        print("\nRunning full preprocessing pipeline...\n")

        # Step 1: Exploratory Analysis
        self.exploratory_analysis()

        # Step 2: Handle Missing Values
        self.handle_missing_values()

        # Step 3: Detect and Handle Outliers
        self.detect_and_handle_outliers()

        # Step 4: Feature Engineering
        self.feature_engineering()

        # Step 5: Normalize Features
        self.normalize_features()

        # Step 6: Save Processed Data
        df_processed = self.save_processed_data()

        print("\n" + "=" * 70)
        print("PREPROCESSING COMPLETE!")
        print("=" * 70)

        return df_processed


def main():
    """Run preprocessing pipeline"""
    # First, export latest data from database
    print("Exporting latest data from database...")
    from query_database import DatabaseQuery
    query = DatabaseQuery()
    query.export_to_csv('hardcover_full_dataset.csv')
    query.close()

    # Run preprocessing
    preprocessor = HardcoverDataPreprocessor('hardcover_full_dataset.csv')
    df_processed = preprocessor.run_full_pipeline()

    print("\nPreprocessed dataset ready for analysis!")
    print(f"File: hardcover_processed.csv")
    print(f"Records: {len(df_processed)}")
    print(f"Features: {len(df_processed.columns)}")


if __name__ == "__main__":
    main()
