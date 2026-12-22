"""
Comprehensive Data Analysis for Hardcover Dataset
Statistical analysis and visualizations for final report
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.cluster import KMeans
import warnings
warnings.filterwarnings('ignore')

# Set style for better-looking plots
sns.set_style('whitegrid')
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10


class HardcoverAnalysis:
    def __init__(self, csv_file='hardcover_processed.csv'):
        """Load processed data"""
        print("=" * 70)
        print("HARDCOVER DATA ANALYSIS")
        print("=" * 70)

        self.df = pd.read_csv(csv_file)
        print(f"\nLoaded {len(self.df)} books with {len(self.df.columns)} features")

    def descriptive_statistics(self):
        """Basic descriptive statistics"""
        print("\n" + "=" * 70)
        print("1. DESCRIPTIVE STATISTICS")
        print("=" * 70)

        # Overall statistics
        print("\n--- Overall Dataset Statistics ---")
        stats_dict = {
            'Total Books': len(self.df),
            'Total Authors': self.df['authors'].nunique(),
            'Average Rating': f"{self.df['rating'].mean():.2f}",
            'Average Pages': f"{self.df['pages'].mean():.0f}",
            'Average Book Age': f"{self.df['book_age'].mean():.1f} years",
            'Most Common Era': self.df['era'].mode()[0],
            'Highly Rated (>=4.0)': f"{(self.df['is_highly_rated'].sum() / len(self.df) * 100):.1f}%"
        }

        for key, value in stats_dict.items():
            print(f"  {key:25}: {value}")

        # Rating statistics by category
        print("\n--- Rating Distribution ---")
        print(self.df['rating_category'].value_counts().sort_index())

        # Length statistics
        print("\n--- Book Length Distribution ---")
        print(self.df['length_category'].value_counts())

        # Era distribution
        print("\n--- Books by Era ---")
        print(self.df['era'].value_counts().sort_index())

        return stats_dict

    def correlation_analysis(self):
        """Analyze correlations between features"""
        print("\n" + "=" * 70)
        print("2. CORRELATION ANALYSIS")
        print("=" * 70)

        # Select numerical features
        numeric_cols = ['pages', 'rating', 'ratings_count', 'users_count',
                       'book_age', 'popularity_score', 'quality_score', 'author_count']

        corr_matrix = self.df[numeric_cols].corr()

        print("\n--- Strongest Correlations with Rating ---")
        rating_corr = corr_matrix['rating'].sort_values(ascending=False)
        for feature, corr in rating_corr.items():
            if feature != 'rating':
                print(f"  {feature:25}: {corr:+.3f}")

        # Create correlation heatmap
        plt.figure(figsize=(12, 10))
        sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm',
                    center=0, square=True, linewidths=1)
        plt.title('Feature Correlation Matrix', fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig('analysis_correlation_heatmap.png', dpi=300, bbox_inches='tight')
        print("\n[SAVED] analysis_correlation_heatmap.png")
        plt.close()

        return corr_matrix

    def rating_analysis(self):
        """Detailed rating analysis"""
        print("\n" + "=" * 70)
        print("3. RATING ANALYSIS")
        print("=" * 70)

        # Rating distribution
        print("\n--- Rating Statistics ---")
        print(f"  Mean:   {self.df['rating'].mean():.3f}")
        print(f"  Median: {self.df['rating'].median():.3f}")
        print(f"  Mode:   {self.df['rating'].mode()[0]:.3f}")
        print(f"  Std:    {self.df['rating'].std():.3f}")
        print(f"  Min:    {self.df['rating'].min():.3f}")
        print(f"  Max:    {self.df['rating'].max():.3f}")

        # Test for normality
        statistic, p_value = stats.normaltest(self.df['rating'])
        print(f"\n  Normality Test (D'Agostino): p-value = {p_value:.4f}")
        if p_value < 0.05:
            print("  [RESULT] Rating distribution is NOT normal (reject null hypothesis)")
        else:
            print("  [RESULT] Rating distribution appears normal")

        # Create visualization
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))

        # Histogram
        axes[0, 0].hist(self.df['rating'], bins=50, edgecolor='black', alpha=0.7)
        axes[0, 0].axvline(self.df['rating'].mean(), color='red', linestyle='--', label='Mean')
        axes[0, 0].axvline(self.df['rating'].median(), color='green', linestyle='--', label='Median')
        axes[0, 0].set_xlabel('Rating')
        axes[0, 0].set_ylabel('Frequency')
        axes[0, 0].set_title('Rating Distribution')
        axes[0, 0].legend()

        # Box plot
        axes[0, 1].boxplot(self.df['rating'], vert=True)
        axes[0, 1].set_ylabel('Rating')
        axes[0, 1].set_title('Rating Box Plot')
        axes[0, 1].grid(True, alpha=0.3)

        # Rating by era
        era_ratings = self.df.groupby('era')['rating'].mean().sort_values()
        axes[1, 0].barh(era_ratings.index, era_ratings.values)
        axes[1, 0].set_xlabel('Average Rating')
        axes[1, 0].set_title('Average Rating by Era')
        axes[1, 0].grid(True, alpha=0.3)

        # Rating by length category
        length_ratings = self.df.groupby('length_category')['rating'].mean()
        length_order = ['Very Short', 'Short', 'Medium', 'Long', 'Epic']
        length_ratings = length_ratings.reindex(length_order)
        axes[1, 1].bar(range(len(length_ratings)), length_ratings.values)
        axes[1, 1].set_xticks(range(len(length_ratings)))
        axes[1, 1].set_xticklabels(length_ratings.index, rotation=45)
        axes[1, 1].set_ylabel('Average Rating')
        axes[1, 1].set_title('Average Rating by Book Length')
        axes[1, 1].grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig('analysis_rating_analysis.png', dpi=300, bbox_inches='tight')
        print("\n[SAVED] analysis_rating_analysis.png")
        plt.close()

    def temporal_analysis(self):
        """Analyze trends over time"""
        print("\n" + "=" * 70)
        print("4. TEMPORAL ANALYSIS")
        print("=" * 70)

        # Books per decade
        decade_counts = self.df.groupby('decade').size().sort_index()
        print("\n--- Books per Decade (Top 10) ---")
        print(decade_counts.tail(10))

        # Average rating over time
        decade_ratings = self.df.groupby('decade')['rating'].mean()
        decade_pages = self.df.groupby('decade')['pages'].mean()

        # Visualization
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))

        # Books published per decade
        axes[0, 0].plot(decade_counts.index, decade_counts.values, marker='o', linewidth=2)
        axes[0, 0].set_xlabel('Decade')
        axes[0, 0].set_ylabel('Number of Books')
        axes[0, 0].set_title('Books Published per Decade')
        axes[0, 0].grid(True, alpha=0.3)

        # Average rating over time
        axes[0, 1].plot(decade_ratings.index, decade_ratings.values, marker='o',
                       color='green', linewidth=2)
        axes[0, 1].set_xlabel('Decade')
        axes[0, 1].set_ylabel('Average Rating')
        axes[0, 1].set_title('Average Rating by Decade')
        axes[0, 1].grid(True, alpha=0.3)

        # Average pages over time
        axes[1, 0].plot(decade_pages.index, decade_pages.values, marker='o',
                       color='orange', linewidth=2)
        axes[1, 0].set_xlabel('Decade')
        axes[1, 0].set_ylabel('Average Pages')
        axes[1, 0].set_title('Average Book Length by Decade')
        axes[1, 0].grid(True, alpha=0.3)

        # Era distribution pie chart
        era_counts = self.df['era'].value_counts()
        axes[1, 1].pie(era_counts.values, labels=era_counts.index, autopct='%1.1f%%')
        axes[1, 1].set_title('Books by Era')

        plt.tight_layout()
        plt.savefig('analysis_temporal_trends.png', dpi=300, bbox_inches='tight')
        print("\n[SAVED] analysis_temporal_trends.png")
        plt.close()

    def length_analysis(self):
        """Analyze book length patterns"""
        print("\n" + "=" * 70)
        print("5. BOOK LENGTH ANALYSIS")
        print("=" * 70)

        print("\n--- Pages Statistics ---")
        print(f"  Mean:   {self.df['pages'].mean():.0f}")
        print(f"  Median: {self.df['pages'].median():.0f}")
        print(f"  Mode:   {self.df['pages'].mode()[0]:.0f}")
        print(f"  Std:    {self.df['pages'].std():.0f}")
        print(f"  Min:    {self.df['pages'].min():.0f}")
        print(f"  Max:    {self.df['pages'].max():.0f}")

        # Relationship between pages and rating
        print("\n--- Pages vs Rating Correlation ---")
        corr = self.df[['pages', 'rating']].corr().iloc[0, 1]
        print(f"  Correlation: {corr:.3f}")

        # Linear regression
        X = self.df[['pages']].values
        y = self.df['rating'].values
        reg = LinearRegression().fit(X, y)
        print(f"  Linear Regression: rating = {reg.coef_[0]:.6f} * pages + {reg.intercept_:.3f}")
        print(f"  R² Score: {reg.score(X, y):.4f}")

        # Visualization
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))

        # Pages distribution
        axes[0, 0].hist(self.df['pages'], bins=50, edgecolor='black', alpha=0.7)
        axes[0, 0].set_xlabel('Pages')
        axes[0, 0].set_ylabel('Frequency')
        axes[0, 0].set_title('Page Count Distribution')
        axes[0, 0].axvline(self.df['pages'].mean(), color='red', linestyle='--', label='Mean')
        axes[0, 0].legend()

        # Scatter: Pages vs Rating
        axes[0, 1].scatter(self.df['pages'], self.df['rating'], alpha=0.3)
        axes[0, 1].plot(self.df['pages'], reg.predict(X), color='red', linewidth=2,
                       label='Linear Fit')
        axes[0, 1].set_xlabel('Pages')
        axes[0, 1].set_ylabel('Rating')
        axes[0, 1].set_title('Pages vs Rating')
        axes[0, 1].legend()
        axes[0, 1].grid(True, alpha=0.3)

        # Length category distribution
        length_counts = self.df['length_category'].value_counts()
        length_order = ['Very Short', 'Short', 'Medium', 'Long', 'Epic']
        length_counts = length_counts.reindex(length_order)
        axes[1, 0].bar(length_counts.index, length_counts.values)
        axes[1, 0].set_xlabel('Length Category')
        axes[1, 0].set_ylabel('Count')
        axes[1, 0].set_title('Books by Length Category')
        axes[1, 0].tick_params(axis='x', rotation=45)
        axes[1, 0].grid(True, alpha=0.3)

        # Box plot: Rating by length
        length_data = [self.df[self.df['length_category'] == cat]['rating'].values
                      for cat in length_order]
        axes[1, 1].boxplot(length_data, labels=length_order)
        axes[1, 1].set_xlabel('Length Category')
        axes[1, 1].set_ylabel('Rating')
        axes[1, 1].set_title('Rating Distribution by Length')
        axes[1, 1].tick_params(axis='x', rotation=45)
        axes[1, 1].grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig('analysis_length_analysis.png', dpi=300, bbox_inches='tight')
        print("\n[SAVED] analysis_length_analysis.png")
        plt.close()

    def popularity_analysis(self):
        """Analyze popularity patterns"""
        print("\n" + "=" * 70)
        print("6. POPULARITY ANALYSIS")
        print("=" * 70)

        # Top books
        print("\n--- Top 10 Most Popular Books (by users) ---")
        top_popular = self.df.nlargest(10, 'users_count')[['title', 'authors', 'users_count', 'rating']]
        for idx, row in top_popular.iterrows():
            print(f"  {row['title'][:40]:40} - {row['users_count']:5.0f} users, Rating: {row['rating']:.2f}")

        print("\n--- Top 10 Highest Rated Books (min 100 ratings) ---")
        top_rated = self.df[self.df['ratings_count'] >= 100].nlargest(10, 'rating')[
            ['title', 'authors', 'rating', 'ratings_count']]
        for idx, row in top_rated.iterrows():
            print(f"  {row['title'][:40]:40} - Rating: {row['rating']:.2f} ({row['ratings_count']} ratings)")

        # Visualization
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))

        # Users distribution
        axes[0, 0].hist(self.df['users_count'], bins=50, edgecolor='black', alpha=0.7)
        axes[0, 0].set_xlabel('Users Count')
        axes[0, 0].set_ylabel('Frequency')
        axes[0, 0].set_title('User Count Distribution')
        axes[0, 0].set_yscale('log')

        # Ratings count distribution
        axes[0, 1].hist(self.df['ratings_count'], bins=50, edgecolor='black',
                       alpha=0.7, color='orange')
        axes[0, 1].set_xlabel('Ratings Count')
        axes[0, 1].set_ylabel('Frequency')
        axes[0, 1].set_title('Ratings Count Distribution')
        axes[0, 1].set_yscale('log')

        # Popularity score vs Rating
        axes[1, 0].scatter(self.df['popularity_score'], self.df['rating'], alpha=0.3)
        axes[1, 0].set_xlabel('Popularity Score')
        axes[1, 0].set_ylabel('Rating')
        axes[1, 0].set_title('Popularity vs Rating')
        axes[1, 0].grid(True, alpha=0.3)

        # Quality score distribution
        axes[1, 1].hist(self.df['quality_score'], bins=50, edgecolor='black',
                       alpha=0.7, color='green')
        axes[1, 1].set_xlabel('Quality Score')
        axes[1, 1].set_ylabel('Frequency')
        axes[1, 1].set_title('Quality Score Distribution')

        plt.tight_layout()
        plt.savefig('analysis_popularity.png', dpi=300, bbox_inches='tight')
        print("\n[SAVED] analysis_popularity.png")
        plt.close()

    def hypothesis_testing(self):
        """Statistical hypothesis tests"""
        print("\n" + "=" * 70)
        print("7. HYPOTHESIS TESTING")
        print("=" * 70)

        # H1: Modern books (2010+) have different ratings than older books
        print("\n--- Hypothesis 1: Modern vs Classic Ratings ---")
        modern = self.df[self.df['release_year'] >= 2010]['rating']
        classic = self.df[self.df['release_year'] < 2010]['rating']

        t_stat, p_value = stats.ttest_ind(modern, classic)
        print(f"  Modern books (2010+): mean = {modern.mean():.3f}, n = {len(modern)}")
        print(f"  Classic books (<2010): mean = {classic.mean():.3f}, n = {len(classic)}")
        print(f"  t-statistic: {t_stat:.4f}")
        print(f"  p-value: {p_value:.6f}")

        if p_value < 0.05:
            print("  → Reject null hypothesis: Ratings ARE significantly different")
        else:
            print("  → Fail to reject: No significant difference")

        # H2: Longer books have higher ratings
        print("\n--- Hypothesis 2: Long vs Short Books ---")
        long_books = self.df[self.df['pages'] > 500]['rating']
        short_books = self.df[self.df['pages'] <= 300]['rating']

        t_stat, p_value = stats.ttest_ind(long_books, short_books)
        print(f"  Long books (>500 pages): mean = {long_books.mean():.3f}, n = {len(long_books)}")
        print(f"  Short books (≤300 pages): mean = {short_books.mean():.3f}, n = {len(short_books)}")
        print(f"  t-statistic: {t_stat:.4f}")
        print(f"  p-value: {p_value:.6f}")

        if p_value < 0.05:
            print("  → Reject null hypothesis: Long books have significantly different ratings")
        else:
            print("  → Fail to reject: No significant difference")

        # H3: Multiple authors vs single author
        print("\n--- Hypothesis 3: Multiple Authors vs Single Author ---")
        multi_author = self.df[self.df['author_count'] > 1]['rating']
        single_author = self.df[self.df['author_count'] == 1]['rating']

        t_stat, p_value = stats.ttest_ind(multi_author, single_author)
        print(f"  Multiple authors: mean = {multi_author.mean():.3f}, n = {len(multi_author)}")
        print(f"  Single author: mean = {single_author.mean():.3f}, n = {len(single_author)}")
        print(f"  t-statistic: {t_stat:.4f}")
        print(f"  p-value: {p_value:.6f}")

        if p_value < 0.05:
            print("  → Reject null hypothesis: Ratings ARE significantly different")
        else:
            print("  → Fail to reject: No significant difference")

    def generate_summary_report(self):
        """Generate text summary report"""
        print("\n" + "=" * 70)
        print("8. GENERATING SUMMARY REPORT")
        print("=" * 70)

        with open('analysis_report.txt', 'w', encoding='utf-8') as f:
            f.write("=" * 70 + "\n")
            f.write("HARDCOVER DATASET ANALYSIS REPORT\n")
            f.write("=" * 70 + "\n\n")

            f.write("DATASET OVERVIEW\n")
            f.write("-" * 70 + "\n")
            f.write(f"Total Books: {len(self.df)}\n")
            f.write(f"Total Features: {len(self.df.columns)}\n")
            f.write(f"Date Range: {self.df['release_year'].min():.0f} - {self.df['release_year'].max():.0f}\n\n")

            f.write("KEY FINDINGS\n")
            f.write("-" * 70 + "\n")
            f.write(f"1. Average book rating: {self.df['rating'].mean():.2f} / 5.0\n")
            f.write(f"2. Average book length: {self.df['pages'].mean():.0f} pages\n")
            f.write(f"3. {(self.df['is_highly_rated'].sum() / len(self.df) * 100):.1f}% of books are highly rated (≥4.0)\n")
            f.write(f"4. Most books are from the {self.df['era'].mode()[0]} era\n")
            f.write(f"5. Most common length category: {self.df['length_category'].mode()[0]}\n\n")

            f.write("CORRELATIONS WITH RATING\n")
            f.write("-" * 70 + "\n")
            corr_matrix = self.df[['rating', 'pages', 'users_count', 'ratings_count', 'book_age']].corr()
            for col in ['pages', 'users_count', 'ratings_count', 'book_age']:
                f.write(f"{col:20}: {corr_matrix.loc['rating', col]:+.3f}\n")

            f.write("\n" + "=" * 70 + "\n")
            f.write("Generated visualizations:\n")
            f.write("  - analysis_correlation_heatmap.png\n")
            f.write("  - analysis_rating_analysis.png\n")
            f.write("  - analysis_temporal_trends.png\n")
            f.write("  - analysis_length_analysis.png\n")
            f.write("  - analysis_popularity.png\n")

        print("[SAVED] analysis_report.txt")

    def run_full_analysis(self):
        """Run complete analysis pipeline"""
        print("\nStarting comprehensive data analysis...\n")

        self.descriptive_statistics()
        self.correlation_analysis()
        self.rating_analysis()
        self.temporal_analysis()
        self.length_analysis()
        self.popularity_analysis()
        self.hypothesis_testing()
        self.generate_summary_report()

        print("\n" + "=" * 70)
        print("ANALYSIS COMPLETE!")
        print("=" * 70)
        print("\nGenerated files:")
        print("  - analysis_correlation_heatmap.png")
        print("  - analysis_rating_analysis.png")
        print("  - analysis_temporal_trends.png")
        print("  - analysis_length_analysis.png")
        print("  - analysis_popularity.png")
        print("  - analysis_report.txt")


def main():
    """Run analysis"""
    analyzer = HardcoverAnalysis('hardcover_processed.csv')
    analyzer.run_full_analysis()


if __name__ == "__main__":
    main()
