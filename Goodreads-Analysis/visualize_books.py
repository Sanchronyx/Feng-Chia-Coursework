import json
import matplotlib.pyplot as plt
import numpy as np
from collections import Counter, defaultdict
import statistics

def load_data(filename="goodreads_books.json"):
    """Load scraped book data from JSON file."""
    with open(filename, 'r', encoding='utf-8') as f:
        return json.load(f)

def plot_rating_distribution(books, save_path="plots/rating_distribution.png"):
    """Plot the distribution of average ratings."""
    ratings = [b['average_rating'] for b in books if b.get('average_rating')]

    if not ratings:
        print(f"Skipped: {save_path} (no rating data)")
        return

    plt.figure(figsize=(10, 6))
    plt.hist(ratings, bins=30, color='steelblue', edgecolor='black', alpha=0.7)
    plt.xlabel('Average Rating', fontsize=12)
    plt.ylabel('Number of Books', fontsize=12)
    plt.title('Distribution of Average Ratings', fontsize=14, fontweight='bold')
    plt.axvline(statistics.mean(ratings), color='red', linestyle='--', linewidth=2, label=f'Mean: {statistics.mean(ratings):.2f}')
    plt.axvline(statistics.median(ratings), color='green', linestyle='--', linewidth=2, label=f'Median: {statistics.median(ratings):.2f}')
    plt.legend()
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Saved: {save_path}")
    plt.close()

def plot_score_distribution(books, save_path="plots/score_distribution.png"):
    """Plot the distribution of list scores."""
    scores = [b['score'] for b in books if b.get('score')]

    if not scores:
        print(f"Skipped: {save_path} (no score data)")
        return

    plt.figure(figsize=(10, 6))
    plt.hist(scores, bins=40, color='darkgreen', edgecolor='black', alpha=0.7)
    plt.xlabel('List Score', fontsize=12)
    plt.ylabel('Number of Books', fontsize=12)
    plt.title('Distribution of List Scores', fontsize=14, fontweight='bold')
    plt.axvline(statistics.mean(scores), color='red', linestyle='--', linewidth=2, label=f'Mean: {statistics.mean(scores):,.0f}')
    plt.axvline(statistics.median(scores), color='green', linestyle='--', linewidth=2, label=f'Median: {statistics.median(scores):,.0f}')
    plt.legend()
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Saved: {save_path}")
    plt.close()

def plot_publication_timeline(books, save_path="plots/publication_timeline.png"):
    """Plot timeline of books by publication year."""
    pub_years = [b['published_year'] for b in books if b.get('published_year') and b['published_year'] > 0]

    if not pub_years:
        print(f"Skipped: {save_path} (no publication year data)")
        return

    # Create bins by decade
    min_year = min(pub_years)
    max_year = max(pub_years)
    bins = range((min_year // 10) * 10, ((max_year // 10) + 1) * 10 + 1, 10)

    plt.figure(figsize=(14, 6))
    plt.hist(pub_years, bins=bins, color='darkorange', edgecolor='black', alpha=0.7)
    plt.xlabel('Publication Year', fontsize=12)
    plt.ylabel('Number of Books', fontsize=12)
    plt.title('Books by Publication Year', fontsize=14, fontweight='bold')
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Saved: {save_path}")
    plt.close()

def plot_top_authors(books, top_n=20, save_path="plots/top_authors.png"):
    """Plot top authors by number of books."""
    author_counts = Counter(b['author'] for b in books if b.get('author'))
    top_authors = author_counts.most_common(top_n)

    if not top_authors:
        print(f"Skipped: {save_path} (no author data)")
        return

    authors = [a[0] for a in top_authors]
    counts = [a[1] for a in top_authors]

    plt.figure(figsize=(12, 10))
    plt.barh(range(len(authors)), counts, color='mediumseagreen', edgecolor='black')
    plt.yticks(range(len(authors)), authors)
    plt.xlabel('Number of Books', fontsize=12)
    plt.ylabel('Author', fontsize=12)
    plt.title(f'Top {top_n} Authors by Number of Books', fontsize=14, fontweight='bold')
    plt.gca().invert_yaxis()
    plt.grid(axis='x', alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Saved: {save_path}")
    plt.close()

def plot_top_genres(books, top_n=20, save_path="plots/top_genres.png"):
    """Plot top genres."""
    genre_counter = Counter()
    for book in books:
        genres_str = book.get('genres')
        if genres_str:
            genres = [g.strip() for g in genres_str.split(',')]
            for genre in genres:
                if genre:
                    genre_counter[genre] += 1

    top_genres = genre_counter.most_common(top_n)

    if not top_genres:
        print(f"Skipped: {save_path} (no genre data)")
        return

    genres = [g[0] for g in top_genres]
    counts = [g[1] for g in top_genres]

    plt.figure(figsize=(12, 10))
    plt.barh(range(len(genres)), counts, color='purple', edgecolor='black', alpha=0.7)
    plt.yticks(range(len(genres)), genres)
    plt.xlabel('Number of Books', fontsize=12)
    plt.ylabel('Genre', fontsize=12)
    plt.title(f'Top {top_n} Genres', fontsize=14, fontweight='bold')
    plt.gca().invert_yaxis()
    plt.grid(axis='x', alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Saved: {save_path}")
    plt.close()

def plot_rating_vs_year(books, save_path="plots/rating_vs_year.png"):
    """Scatter plot of rating vs publication year."""
    data = [(b['published_year'], b['average_rating'])
            for b in books
            if b.get('published_year') and b.get('average_rating') and b['published_year'] > 0]

    if not data:
        print(f"Skipped: {save_path} (no year/rating data)")
        return

    years = [d[0] for d in data]
    ratings = [d[1] for d in data]

    plt.figure(figsize=(12, 6))
    plt.scatter(years, ratings, alpha=0.5, s=30, color='royalblue')
    plt.xlabel('Publication Year', fontsize=12)
    plt.ylabel('Average Rating', fontsize=12)
    plt.title('Average Rating vs Publication Year', fontsize=14, fontweight='bold')

    # Add trend line
    z = np.polyfit(years, ratings, 1)
    p = np.poly1d(z)
    plt.plot(sorted(years), p(sorted(years)), "r--", alpha=0.8, linewidth=2, label=f'Trend line')
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Saved: {save_path}")
    plt.close()

def plot_rating_vs_popularity(books, save_path="plots/rating_vs_popularity.png"):
    """Scatter plot of rating vs number of ratings (popularity)."""
    data = [(b['rating_count'], b['average_rating'])
            for b in books
            if b.get('rating_count') and b.get('average_rating')]

    if not data:
        print(f"Skipped: {save_path} (no rating count data)")
        return

    rating_counts = [d[0] for d in data]
    ratings = [d[1] for d in data]

    plt.figure(figsize=(12, 6))
    plt.scatter(rating_counts, ratings, alpha=0.5, s=30, color='darkgreen')
    plt.xlabel('Number of Ratings (Popularity)', fontsize=12)
    plt.ylabel('Average Rating', fontsize=12)
    plt.title('Average Rating vs Popularity', fontsize=14, fontweight='bold')
    plt.xscale('log')  # Log scale for better visibility
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Saved: {save_path}")
    plt.close()

def plot_score_vs_rating(books, save_path="plots/score_vs_rating.png"):
    """Scatter plot of list score vs average rating."""
    data = [(b['score'], b['average_rating'])
            for b in books
            if b.get('score') and b.get('average_rating')]

    if not data:
        print(f"Skipped: {save_path} (no score/rating data)")
        return

    scores = [d[0] for d in data]
    ratings = [d[1] for d in data]

    plt.figure(figsize=(12, 6))
    plt.scatter(scores, ratings, alpha=0.5, s=30, color='crimson')
    plt.xlabel('List Score', fontsize=12)
    plt.ylabel('Average Rating', fontsize=12)
    plt.title('List Score vs Average Rating', fontsize=14, fontweight='bold')

    # Add trend line
    z = np.polyfit(scores, ratings, 1)
    p = np.poly1d(z)
    plt.plot(sorted(scores), p(sorted(scores)), "b--", alpha=0.8, linewidth=2, label=f'Trend line')
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Saved: {save_path}")
    plt.close()

def plot_page_count_distribution(books, save_path="plots/page_count_distribution.png"):
    """Plot distribution of page counts."""
    page_counts = [b['page_count'] for b in books if b.get('page_count') and b['page_count'] < 1500]

    if not page_counts:
        print(f"Skipped: {save_path} (no page count data)")
        return

    plt.figure(figsize=(10, 6))
    plt.hist(page_counts, bins=40, color='coral', edgecolor='black', alpha=0.7)
    plt.xlabel('Page Count', fontsize=12)
    plt.ylabel('Number of Books', fontsize=12)
    plt.title('Distribution of Page Counts', fontsize=14, fontweight='bold')
    plt.axvline(statistics.mean(page_counts), color='red', linestyle='--', linewidth=2,
                label=f'Mean: {int(statistics.mean(page_counts))} pages')
    plt.axvline(statistics.median(page_counts), color='green', linestyle='--', linewidth=2,
                label=f'Median: {int(statistics.median(page_counts))} pages')
    plt.legend()
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Saved: {save_path}")
    plt.close()

def plot_century_comparison(books, save_path="plots/century_comparison.png"):
    """Compare books by century."""
    century_data = defaultdict(lambda: {'count': 0, 'ratings': []})

    for book in books:
        year = book.get('published_year') or book.get('original_publication_year')
        if year and year > 0:
            century = (year // 100) * 100
            if century >= 1500:  # Focus on modern books
                century_label = f"{century}s"
                century_data[century_label]['count'] += 1
                if book.get('average_rating'):
                    century_data[century_label]['ratings'].append(book['average_rating'])

    if not century_data:
        print(f"Skipped: {save_path} (no century data)")
        return

    # Prepare data
    centuries = sorted(century_data.keys())
    counts = [century_data[c]['count'] for c in centuries]
    avg_ratings = [statistics.mean(century_data[c]['ratings']) if century_data[c]['ratings'] else 0
                   for c in centuries]

    # Create subplot
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Books per century
    ax1.bar(range(len(centuries)), counts, color='steelblue', edgecolor='black', alpha=0.7)
    ax1.set_xticks(range(len(centuries)))
    ax1.set_xticklabels(centuries, rotation=45)
    ax1.set_xlabel('Century', fontsize=12)
    ax1.set_ylabel('Number of Books', fontsize=12)
    ax1.set_title('Books by Century', fontsize=12, fontweight='bold')
    ax1.grid(axis='y', alpha=0.3)

    # Average rating per century
    ax2.bar(range(len(centuries)), avg_ratings, color='darkorange', edgecolor='black', alpha=0.7)
    ax2.set_xticks(range(len(centuries)))
    ax2.set_xticklabels(centuries, rotation=45)
    ax2.set_xlabel('Century', fontsize=12)
    ax2.set_ylabel('Average Rating', fontsize=12)
    ax2.set_title('Average Rating by Century', fontsize=12, fontweight='bold')
    ax2.set_ylim([3.5, 4.5])
    ax2.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Saved: {save_path}")
    plt.close()

def plot_top_rated_books(books, top_n=25, save_path="plots/top_rated_books.png"):
    """Plot top rated books (with minimum rating threshold)."""
    # Filter books with at least 1000 ratings
    qualified = [(b['title'], b['average_rating'], b['rating_count'])
                 for b in books
                 if b.get('average_rating') and b.get('rating_count', 0) >= 1000]

    if not qualified:
        print(f"Skipped: {save_path} (no books with 1000+ ratings)")
        return

    qualified.sort(key=lambda x: x[1], reverse=True)
    top_books = qualified[:top_n]

    titles = [t[0][:40] + '...' if len(t[0]) > 40 else t[0] for t in top_books]
    ratings = [t[1] for t in top_books]
    colors = plt.cm.RdYlGn([r/5.0 for r in ratings])  # Color by rating

    plt.figure(figsize=(12, 12))
    plt.barh(range(len(titles)), ratings, color=colors, edgecolor='black')
    plt.yticks(range(len(titles)), titles, fontsize=9)
    plt.xlabel('Average Rating', fontsize=12)
    plt.ylabel('Book Title', fontsize=12)
    plt.title(f'Top {top_n} Highest Rated Books (min 1000 ratings)', fontsize=14, fontweight='bold')
    plt.xlim([3.5, 5.0])
    plt.gca().invert_yaxis()
    plt.grid(axis='x', alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Saved: {save_path}")
    plt.close()

def plot_top_scored_books(books, top_n=25, save_path="plots/top_scored_books.png"):
    """Plot top books by list score."""
    scored = [(b['title'], b['score'], b.get('rank', 999))
              for b in books if b.get('score')]

    if not scored:
        print(f"Skipped: {save_path} (no score data)")
        return

    scored.sort(key=lambda x: x[1], reverse=True)
    top_books = scored[:top_n]

    titles = [f"#{t[2]} {t[0][:35]}" + ('...' if len(t[0]) > 35 else '') for t in top_books]
    scores = [t[1] for t in top_books]

    plt.figure(figsize=(12, 12))
    plt.barh(range(len(titles)), scores, color='teal', edgecolor='black', alpha=0.7)
    plt.yticks(range(len(titles)), titles, fontsize=9)
    plt.xlabel('List Score', fontsize=12)
    plt.ylabel('Book Title', fontsize=12)
    plt.title(f'Top {top_n} Books by List Score', fontsize=14, fontweight='bold')
    plt.gca().invert_yaxis()
    plt.grid(axis='x', alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Saved: {save_path}")
    plt.close()

def plot_awards_distribution(books, save_path="plots/awards_distribution.png"):
    """Plot distribution of books with/without awards."""
    with_awards = sum(1 for b in books if b.get('awards'))
    without_awards = len(books) - with_awards

    if with_awards == 0 and without_awards == 0:
        print(f"Skipped: {save_path} (no data)")
        return

    labels = ['With Awards', 'Without Awards']
    sizes = [with_awards, without_awards]
    colors = ['gold', 'lightgray']
    explode = (0.1, 0)

    plt.figure(figsize=(8, 8))
    plt.pie(sizes, explode=explode, labels=labels, colors=colors, autopct='%1.1f%%',
            shadow=True, startangle=90, textprops={'fontsize': 12})
    plt.title('Books With vs Without Awards', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Saved: {save_path}")
    plt.close()

def plot_language_distribution(books, top_n=10, save_path="plots/language_distribution.png"):
    """Plot language distribution."""
    lang_counter = Counter(b.get('language') for b in books if b.get('language'))
    top_langs = lang_counter.most_common(top_n)

    if not top_langs:
        print(f"Skipped: {save_path} (no language data)")
        return

    languages = [l[0] for l in top_langs]
    counts = [l[1] for l in top_langs]

    plt.figure(figsize=(10, 6))
    plt.bar(range(len(languages)), counts, color='skyblue', edgecolor='black', alpha=0.7)
    plt.xticks(range(len(languages)), languages, rotation=45, ha='right')
    plt.xlabel('Language', fontsize=12)
    plt.ylabel('Number of Books', fontsize=12)
    plt.title(f'Top {top_n} Languages', fontsize=14, fontweight='bold')
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Saved: {save_path}")
    plt.close()

def plot_format_distribution(books, top_n=10, save_path="plots/format_distribution.png"):
    """Plot format distribution."""
    format_counter = Counter(b.get('format') for b in books if b.get('format'))
    top_formats = format_counter.most_common(top_n)

    if not top_formats:
        print(f"Skipped: {save_path} (no format data)")
        return

    formats = [f[0] for f in top_formats]
    counts = [f[1] for f in top_formats]

    plt.figure(figsize=(10, 6))
    plt.bar(range(len(formats)), counts, color='salmon', edgecolor='black', alpha=0.7)
    plt.xticks(range(len(formats)), formats, rotation=45, ha='right')
    plt.xlabel('Format', fontsize=12)
    plt.ylabel('Number of Books', fontsize=12)
    plt.title(f'Top {top_n} Book Formats', fontsize=14, fontweight='bold')
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Saved: {save_path}")
    plt.close()

def create_all_visualizations(books):
    """Create all visualizations."""
    import os
    os.makedirs('plots', exist_ok=True)

    print("Creating visualizations...")
    print("-" * 50)

    plot_rating_distribution(books)
    plot_score_distribution(books)
    plot_publication_timeline(books)
    plot_top_authors(books)
    plot_top_genres(books)
    plot_rating_vs_year(books)
    plot_rating_vs_popularity(books)
    plot_score_vs_rating(books)
    plot_page_count_distribution(books)
    plot_century_comparison(books)
    plot_top_rated_books(books)
    plot_top_scored_books(books)
    plot_awards_distribution(books)
    plot_language_distribution(books)
    plot_format_distribution(books)

    print("-" * 50)
    print("All visualizations created successfully!")
    print("Check the 'plots/' directory for output files.")

if __name__ == "__main__":
    print("Loading data...")
    books = load_data("goodreads_books.json")
    print(f"Loaded {len(books)} books\n")

    create_all_visualizations(books)
