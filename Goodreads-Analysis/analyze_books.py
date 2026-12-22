import json
import csv
from collections import Counter, defaultdict
import statistics
import re
from datetime import datetime

def load_data(filename="goodreads_books.json"):
    """Load scraped book data from JSON file."""
    with open(filename, 'r', encoding='utf-8') as f:
        return json.load(f)

def basic_statistics(books):
    """Calculate and display basic statistics about the books."""
    print("=" * 80)
    print("BASIC STATISTICS")
    print("=" * 80)

    total_books = len(books)
    print(f"\nTotal books analyzed: {total_books}")

    # Rating statistics
    ratings = [b['average_rating'] for b in books if b.get('average_rating')]
    if ratings:
        print(f"\nRating Statistics:")
        print(f"  Average rating: {statistics.mean(ratings):.2f}")
        print(f"  Median rating: {statistics.median(ratings):.2f}")
        print(f"  Std deviation: {statistics.stdev(ratings):.2f}")
        print(f"  Min rating: {min(ratings):.2f}")
        print(f"  Max rating: {max(ratings):.2f}")

    # Rating count statistics
    rating_counts = [b['rating_count'] for b in books if b.get('rating_count')]
    if rating_counts:
        print(f"\nRating Count Statistics:")
        print(f"  Average # of ratings: {statistics.mean(rating_counts):,.0f}")
        print(f"  Median # of ratings: {statistics.median(rating_counts):,.0f}")
        print(f"  Most rated book: {max(rating_counts):,} ratings")

    # Score statistics (for ranked lists)
    scores = [b['score'] for b in books if b.get('score')]
    if scores:
        print(f"\nList Score Statistics:")
        print(f"  Average score: {statistics.mean(scores):,.0f}")
        print(f"  Median score: {statistics.median(scores):,.0f}")

    # Voter statistics
    voters = [b['num_voters'] for b in books if b.get('num_voters')]
    if voters:
        print(f"\nVoter Statistics:")
        print(f"  Average # of voters: {statistics.mean(voters):,.0f}")
        print(f"  Median # of voters: {statistics.median(voters):,.0f}")

    # Publication year statistics
    pub_years = [b['published_year'] for b in books if b.get('published_year')]
    if pub_years:
        print(f"\nPublication Year Statistics:")
        print(f"  Earliest: {min(pub_years)}")
        print(f"  Latest: {max(pub_years)}")
        print(f"  Average year: {int(statistics.mean(pub_years))}")
        print(f"  Median year: {int(statistics.median(pub_years))}")

    # Page count statistics
    page_counts = [b['page_count'] for b in books if b.get('page_count')]
    if page_counts:
        print(f"\nPage Count Statistics:")
        print(f"  Average pages: {int(statistics.mean(page_counts))}")
        print(f"  Median pages: {int(statistics.median(page_counts))}")
        print(f"  Shortest: {min(page_counts)} pages")
        print(f"  Longest: {max(page_counts)} pages")

def top_books_analysis(books):
    """Analyze and display top books by various metrics."""
    print("\n" + "=" * 80)
    print("TOP BOOKS ANALYSIS")
    print("=" * 80)

    # Top 10 by score
    print("\nTop 10 Books by List Score:")
    scored = [(b.get('rank'), b.get('title', 'Unknown'), b.get('author', 'Unknown'), b.get('score', 0))
               for b in books if b.get('score')]
    scored.sort(key=lambda x: x[3], reverse=True)
    for i, (rank, title, author, score) in enumerate(scored[:10], 1):
        rank_str = f"#{rank}" if rank else "N/A"
        author_str = author if author else "Unknown"
        print(f"  {i:2d}. {rank_str:5s} {title[:45]:45s} by {author_str[:25]:25s} - {score:,} pts")

    # Top 10 highest rated
    print("\nTop 10 Highest Rated Books (min 1000 ratings):")
    rated = [(b.get('rank'), b.get('title', 'Unknown'), b.get('author', 'Unknown'),
              b.get('average_rating', 0), b.get('rating_count', 0))
             for b in books if b.get('average_rating') and b.get('rating_count', 0) >= 1000]
    rated.sort(key=lambda x: x[3], reverse=True)
    for i, (rank, title, author, rating, count) in enumerate(rated[:10], 1):
        rank_str = f"#{rank}" if rank else "N/A"
        author_str = author if author else "Unknown"
        print(f"  {i:2d}. {rank_str:5s} {title[:45]:45s} - {rating:.2f} ({count:,} ratings)")

    # Top 10 most rated
    print("\nTop 10 Most Rated Books:")
    most_rated = [(b.get('rank'), b.get('title', 'Unknown'), b.get('author', 'Unknown'),
                   b.get('rating_count', 0))
                  for b in books if b.get('rating_count')]
    most_rated.sort(key=lambda x: x[3], reverse=True)
    for i, (rank, title, author, count) in enumerate(most_rated[:10], 1):
        rank_str = f"#{rank}" if rank else "N/A"
        author_str = author if author else "Unknown"
        print(f"  {i:2d}. {rank_str:5s} {title[:45]:45s} - {count:,} ratings")

    # Top 10 most voted
    print("\nTop 10 Most Voted Books on List:")
    most_voted = [(b.get('rank'), b.get('title', 'Unknown'), b.get('author', 'Unknown'),
                   b.get('num_voters', 0))
                  for b in books if b.get('num_voters')]
    most_voted.sort(key=lambda x: x[3], reverse=True)
    for i, (rank, title, author, voters) in enumerate(most_voted[:10], 1):
        rank_str = f"#{rank}" if rank else "N/A"
        author_str = author if author else "Unknown"
        print(f"  {i:2d}. {rank_str:5s} {title[:45]:45s} - {voters:,} voters")

def author_analysis(books):
    """Analyze authors with multiple books."""
    print("\n" + "=" * 80)
    print("AUTHOR ANALYSIS")
    print("=" * 80)

    # Count books per author
    author_books = defaultdict(list)
    author_ratings = defaultdict(list)
    author_scores = defaultdict(list)

    for book in books:
        author = book.get('author')
        if author:
            author_books[author].append(book['title'])
            if book.get('average_rating'):
                author_ratings[author].append(book['average_rating'])
            if book.get('score'):
                author_scores[author].append(book['score'])

    # Authors with most books
    print("\nAuthors with Most Books in List:")
    author_counts = [(author, len(titles)) for author, titles in author_books.items()]
    author_counts.sort(key=lambda x: x[1], reverse=True)
    for i, (author, count) in enumerate(author_counts[:20], 1):
        avg_rating = statistics.mean(author_ratings[author]) if author_ratings[author] else 0
        avg_score = statistics.mean(author_scores[author]) if author_scores[author] else 0
        print(f"  {i:2d}. {author:35s} - {count:2d} books (avg rating: {avg_rating:.2f}, avg score: {avg_score:,.0f})")

    # Top rated authors (with at least 2 books)
    print("\nTop Rated Authors (min 2 books):")
    author_avg_ratings = [(author, statistics.mean(ratings))
                          for author, ratings in author_ratings.items()
                          if len(ratings) >= 2]
    author_avg_ratings.sort(key=lambda x: x[1], reverse=True)
    for i, (author, avg) in enumerate(author_avg_ratings[:15], 1):
        book_count = len(author_books[author])
        print(f"  {i:2d}. {author:35s} - {avg:.2f} avg ({book_count} books)")

def genre_analysis(books):
    """Analyze genre distribution."""
    print("\n" + "=" * 80)
    print("GENRE ANALYSIS")
    print("=" * 80)

    # Count individual genres
    genre_counter = Counter()
    genre_ratings = defaultdict(list)
    genre_scores = defaultdict(list)

    for book in books:
        genres_str = book.get('genres')
        if genres_str:
            genres = [g.strip() for g in genres_str.split(',')]
            for genre in genres:
                if genre:
                    genre_counter[genre] += 1
                    if book.get('average_rating'):
                        genre_ratings[genre].append(book['average_rating'])
                    if book.get('score'):
                        genre_scores[genre].append(book['score'])

    print("\nTop 25 Most Common Genres:")
    for i, (genre, count) in enumerate(genre_counter.most_common(25), 1):
        avg_rating = statistics.mean(genre_ratings[genre]) if genre_ratings[genre] else 0
        avg_score = statistics.mean(genre_scores[genre]) if genre_scores[genre] else 0
        print(f"  {i:2d}. {genre:30s} - {count:4d} books (avg: {avg_rating:.2f}, score: {avg_score:,.0f})")

def publication_trends(books):
    """Analyze publication trends by century/decade."""
    print("\n" + "=" * 80)
    print("PUBLICATION TRENDS")
    print("=" * 80)

    # Group by century
    century_counter = Counter()
    century_ratings = defaultdict(list)

    for book in books:
        year = book.get('published_year') or book.get('original_publication_year')
        if year and year > 0:
            century = (year // 100) * 100
            century_label = f"{century}s" if century >= 1000 else f"{century}s CE"
            century_counter[century_label] += 1
            if book.get('average_rating'):
                century_ratings[century_label].append(book['average_rating'])

    print("\nBooks by Century:")
    for century, count in sorted(century_counter.items()):
        avg_rating = statistics.mean(century_ratings[century]) if century_ratings[century] else 0
        print(f"  {century:10s}: {count:4d} books (avg rating: {avg_rating:.2f})")

    # Group by decade (20th and 21st century only)
    decade_counter = Counter()
    for book in books:
        year = book.get('published_year') or book.get('original_publication_year')
        if year and 1900 <= year < 2030:
            decade = (year // 10) * 10
            decade_counter[decade] += 1

    print("\nBooks by Decade (1900-present):")
    for decade in sorted(decade_counter.keys()):
        count = decade_counter[decade]
        bar = '█' * (count // 5)
        print(f"  {decade}s: {count:4d} {bar}")

def awards_analysis(books):
    """Analyze books with awards."""
    print("\n" + "=" * 80)
    print("AWARDS ANALYSIS")
    print("=" * 80)

    books_with_awards = [b for b in books if b.get('awards')]
    print(f"\nBooks with awards: {len(books_with_awards)} ({len(books_with_awards)/len(books)*100:.1f}%)")

    # Count award counts
    award_count_dist = Counter(b.get('award_count', 0) for b in books if b.get('award_count'))
    print(f"\nAward Count Distribution:")
    for count in sorted(award_count_dist.keys()):
        if count > 0:
            num_books = award_count_dist[count]
            print(f"  {count} award(s): {num_books} books")

    # Count individual awards
    award_counter = Counter()
    for book in books_with_awards:
        awards_str = book.get('awards', '')
        if awards_str:
            awards = [a.strip() for a in awards_str.split(',')]
            for award in awards:
                if award:
                    award_counter[award] += 1

    print("\nMost Common Awards:")
    for i, (award, count) in enumerate(award_counter.most_common(20), 1):
        print(f"  {i:2d}. {award[:65]:65s} - {count:2d} books")

def language_analysis(books):
    """Analyze language distribution."""
    print("\n" + "=" * 80)
    print("LANGUAGE ANALYSIS")
    print("=" * 80)

    lang_counter = Counter(b.get('language') for b in books if b.get('language'))
    print(f"\nLanguage Distribution:")
    for i, (lang, count) in enumerate(lang_counter.most_common(15), 1):
        pct = count / len(books) * 100
        print(f"  {i:2d}. {lang:25s} - {count:4d} books ({pct:5.1f}%)")

def format_analysis(books):
    """Analyze book format distribution."""
    print("\n" + "=" * 80)
    print("FORMAT ANALYSIS")
    print("=" * 80)

    format_counter = Counter(b.get('format') for b in books if b.get('format'))
    print(f"\nFormat Distribution:")
    for i, (fmt, count) in enumerate(format_counter.most_common(15), 1):
        pct = count / len(books) * 100
        print(f"  {i:2d}. {fmt:30s} - {count:4d} books ({pct:5.1f}%)")

def character_analysis(books):
    """Analyze most mentioned characters."""
    print("\n" + "=" * 80)
    print("CHARACTER ANALYSIS")
    print("=" * 80)

    books_with_chars = [b for b in books if b.get('characters')]
    print(f"\nBooks with character info: {len(books_with_chars)} ({len(books_with_chars)/len(books)*100:.1f}%)")

    char_counter = Counter()
    for book in books_with_chars:
        chars_str = book.get('characters', '')
        if chars_str:
            chars = [c.strip() for c in chars_str.split(',')]
            for char in chars:
                if char:
                    char_counter[char] += 1

    print("\nMost Frequently Mentioned Characters:")
    for i, (char, count) in enumerate(char_counter.most_common(20), 1):
        print(f"  {i:2d}. {char:30s} - {count:2d} books")

def places_analysis(books):
    """Analyze most common settings/places."""
    print("\n" + "=" * 80)
    print("PLACES/SETTINGS ANALYSIS")
    print("=" * 80)

    books_with_places = [b for b in books if b.get('places')]
    print(f"\nBooks with place info: {len(books_with_places)} ({len(books_with_places)/len(books)*100:.1f}%)")

    place_counter = Counter()
    for book in books_with_places:
        places_str = book.get('places', '')
        if places_str:
            places = [p.strip() for p in places_str.split(',')]
            for place in places:
                if place:
                    place_counter[place] += 1

    print("\nMost Common Settings/Places:")
    for i, (place, count) in enumerate(place_counter.most_common(20), 1):
        print(f"  {i:2d}. {place:30s} - {count:2d} books")

def correlation_analysis(books):
    """Analyze correlations between different metrics."""
    print("\n" + "=" * 80)
    print("CORRELATION ANALYSIS")
    print("=" * 80)

    # Filter books with complete data for correlation
    complete_books = [b for b in books if all([
        b.get('published_year'),
        b.get('average_rating'),
        b.get('rating_count'),
        b.get('page_count')
    ])]

    print(f"\nAnalyzing {len(complete_books)} books with complete data...")

    # Publication year vs rating
    pub_years = [b['published_year'] for b in complete_books]
    ratings = [b['average_rating'] for b in complete_books]
    correlation = calculate_correlation(pub_years, ratings)
    print(f"\nPublication Year vs Average Rating: {correlation:.3f}")
    if abs(correlation) < 0.1:
        print("  → Very weak correlation")
    elif correlation > 0:
        print("  → Newer books tend to be rated slightly higher")
    else:
        print("  → Older books tend to be rated slightly higher")

    # Score vs rating
    scored_books = [b for b in complete_books if b.get('score')]
    if scored_books:
        scores = [b['score'] for b in scored_books]
        score_ratings = [b['average_rating'] for b in scored_books]
        correlation = calculate_correlation(scores, score_ratings)
        print(f"\nList Score vs Average Rating: {correlation:.3f}")
        if correlation > 0.3:
            print("  → Higher scored books tend to be rated higher")

    # Rating count vs rating
    rating_counts = [b['rating_count'] for b in complete_books]
    correlation = calculate_correlation(rating_counts, ratings)
    print(f"\nRating Count vs Average Rating: {correlation:.3f}")
    if abs(correlation) < 0.1:
        print("  → Number of ratings doesn't affect average rating much")

    # Page count vs rating
    pages = [b['page_count'] for b in complete_books]
    correlation = calculate_correlation(pages, ratings)
    print(f"\nPage Count vs Average Rating: {correlation:.3f}")
    if abs(correlation) < 0.1:
        print("  → Book length doesn't significantly affect ratings")

def calculate_correlation(x, y):
    """Calculate Pearson correlation coefficient."""
    if len(x) != len(y) or len(x) < 2:
        return 0

    n = len(x)
    mean_x = statistics.mean(x)
    mean_y = statistics.mean(y)

    numerator = sum((x[i] - mean_x) * (y[i] - mean_y) for i in range(n))
    denominator_x = sum((x[i] - mean_x) ** 2 for i in range(n))
    denominator_y = sum((y[i] - mean_y) ** 2 for i in range(n))

    if denominator_x == 0 or denominator_y == 0:
        return 0

    return numerator / ((denominator_x * denominator_y) ** 0.5)

def description_analysis(books):
    """Analyze book descriptions for common themes and keywords."""
    print("\n" + "=" * 80)
    print("DESCRIPTION TEXT ANALYSIS")
    print("=" * 80)

    books_with_desc = [b for b in books if b.get('description')]
    print(f"\nBooks with descriptions: {len(books_with_desc)} ({len(books_with_desc)/len(books)*100:.1f}%)")

    # Combine all descriptions
    all_text = ' '.join([b['description'] for b in books_with_desc])

    # Common keywords (excluding common words)
    stop_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
        'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
        'should', 'may', 'might', 'must', 'can', 'his', 'her', 'their', 'its',
        'this', 'that', 'these', 'those', 'he', 'she', 'it', 'they', 'them',
        'when', 'where', 'who', 'which', 'what', 'how', 'why', 'all', 'each',
        'every', 'both', 'few', 'more', 'most', 'other', 'some', 'such', 'than',
        'too', 'very', 'one', 'two', 'into', 'about', 'after', 'before', 'between',
        'through', 'during', 'while', 'out', 'up', 'down', 'over', 'under', 'again'
    }

    # Extract words and count
    words = re.findall(r'\b[a-z]+\b', all_text.lower())
    word_counter = Counter(w for w in words if w not in stop_words and len(w) > 3)

    print("\nMost Common Keywords in Descriptions:")
    for i, (word, count) in enumerate(word_counter.most_common(30), 1):
        print(f"  {i:2d}. {word:15s} - {count:4d} occurrences")

    # Theme detection (simple keyword matching)
    themes = {
        'love': ['love', 'romance', 'lover', 'romantic', 'passion', 'heart'],
        'war': ['war', 'battle', 'soldier', 'conflict', 'military', 'army'],
        'death': ['death', 'dead', 'dying', 'murdered', 'killed', 'grave'],
        'family': ['family', 'father', 'mother', 'son', 'daughter', 'brother', 'sister'],
        'society': ['society', 'social', 'class', 'wealth', 'poverty', 'power'],
        'journey': ['journey', 'travel', 'adventure', 'quest', 'voyage'],
        'coming-of-age': ['young', 'youth', 'childhood', 'growing', 'becoming'],
        'mystery': ['mystery', 'secret', 'mysterious', 'hidden', 'detective'],
    }

    print("\nTheme Prevalence (books mentioning theme in description):")
    for theme, keywords in themes.items():
        count = sum(1 for b in books_with_desc
                   if any(kw in b['description'].lower() for kw in keywords))
        percentage = count / len(books_with_desc) * 100
        bar = '█' * int(percentage / 2)
        print(f"  {theme:20s}: {count:4d} ({percentage:5.1f}%) {bar}")

def derived_fields_analysis(books):
    """Analyze derived fields added during data cleaning."""
    print("\n" + "=" * 80)
    print("DERIVED FIELDS ANALYSIS")
    print("=" * 80)

    # Popularity index analysis
    popularity_scores = [b.get('popularity_index', 0) for b in books if b.get('popularity_index')]
    if popularity_scores:
        print("\nPopularity Index Statistics:")
        print(f"  Average: {statistics.mean(popularity_scores):.2f}")
        print(f"  Median: {statistics.median(popularity_scores):.2f}")
        print(f"  Max: {max(popularity_scores):.2f}")

        # Top books by popularity index
        print("\nTop 10 Books by Popularity Index:")
        popular = [(b.get('title', 'Unknown'), b.get('popularity_index', 0))
                   for b in books if b.get('popularity_index')]
        popular.sort(key=lambda x: x[1], reverse=True)
        for i, (title, pop) in enumerate(popular[:10], 1):
            print(f"  {i:2d}. {title[:50]:50s} - {pop:.2f}")

    # Rating reliability distribution
    print("\nRating Reliability Distribution:")
    reliability_counter = Counter(b.get('rating_reliability', 'Unknown') for b in books)
    for reliability, count in reliability_counter.most_common():
        pct = count / len(books) * 100
        print(f"  {reliability:15s}: {count:4d} books ({pct:5.1f}%)")

    # Book length category distribution
    print("\nBook Length Category Distribution:")
    length_counter = Counter(b.get('length_category', 'Unknown') for b in books)
    for category, count in length_counter.most_common():
        pct = count / len(books) * 100
        bar = '█' * int(pct / 2)
        print(f"  {category:15s}: {count:4d} ({pct:5.1f}%) {bar}")

    # Genre count analysis
    genre_counts = [b.get('genre_count', 0) for b in books if b.get('genre_count')]
    if genre_counts:
        print("\nGenre Count Statistics:")
        print(f"  Average genres per book: {statistics.mean(genre_counts):.1f}")
        print(f"  Median genres per book: {statistics.median(genre_counts):.0f}")
        print(f"  Max genres for a book: {max(genre_counts)}")

        # Books with most genres
        print("\nBooks with Most Genre Tags:")
        multi_genre = [(b.get('title', 'Unknown'), b.get('genre_count', 0))
                       for b in books if b.get('genre_count', 0) > 0]
        multi_genre.sort(key=lambda x: x[1], reverse=True)
        for i, (title, count) in enumerate(multi_genre[:10], 1):
            print(f"  {i:2d}. {title[:50]:50s} - {count} genres")

    # Publication decade trends
    decade_counter = Counter(b.get('publication_decade') for b in books if b.get('publication_decade'))
    if decade_counter:
        print("\nBooks by Publication Decade (Top 10):")
        for decade, count in sorted(decade_counter.items(), reverse=True)[:10]:
            print(f"  {decade}s: {count:4d} books")

def generate_report(books, output_file="analysis_report.txt"):
    """Generate a comprehensive analysis report."""
    import sys

    # Redirect stdout to file
    original_stdout = sys.stdout
    with open(output_file, 'w', encoding='utf-8') as f:
        sys.stdout = f

        print(f"GOODREADS BOOK LIST ANALYSIS REPORT")
        print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Dataset: {len(books)} books\n")

        basic_statistics(books)
        top_books_analysis(books)
        author_analysis(books)
        genre_analysis(books)
        publication_trends(books)
        awards_analysis(books)
        language_analysis(books)
        format_analysis(books)
        character_analysis(books)
        places_analysis(books)
        derived_fields_analysis(books)
        correlation_analysis(books)
        description_analysis(books)

    sys.stdout = original_stdout
    print(f"\nReport saved to {output_file}")

if __name__ == "__main__":
    # Load the data
    print("Loading data...")

    # Try to load cleaned data first, fallback to original
    try:
        books = load_data("goodreads_books_cleaned.json")
        print("Loaded cleaned dataset")
    except FileNotFoundError:
        print("Cleaned data not found, loading original dataset...")
        books = load_data("goodreads_books.json")
        print("Note: For best results, run data_cleaning.py first")

    # Run all analyses and save to file
    generate_report(books)

    # Also print to console
    print("\n" + "=" * 80)
    print("DISPLAYING ANALYSIS")
    print("=" * 80 + "\n")

    basic_statistics(books)
    top_books_analysis(books)
    author_analysis(books)
    genre_analysis(books)
    publication_trends(books)
    awards_analysis(books)
    language_analysis(books)
    format_analysis(books)
    character_analysis(books)
    places_analysis(books)
    derived_fields_analysis(books)
    correlation_analysis(books)
    description_analysis(books)

    print("\n" + "=" * 80)
    print("Analysis complete!")
    print("=" * 80)
