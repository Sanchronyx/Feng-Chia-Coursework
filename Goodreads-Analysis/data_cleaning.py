"""
Data Cleaning and Preprocessing Module for Goodreads Book Data

This module provides comprehensive data cleaning functions including:
- Data validation and standardization
- Categorical data cleaning
- Derived field calculation
- Outlier detection
- Data quality reporting
"""

import re
import json
from collections import defaultdict, Counter
from datetime import datetime
import statistics


class DataCleaner:
    """Comprehensive data cleaning for Goodreads book data."""

    def __init__(self):
        self.cleaning_log = {
            'duplicates_removed': 0,
            'invalid_years_fixed': 0,
            'invalid_ratings_fixed': 0,
            'invalid_pages_fixed': 0,
            'outliers_detected': [],
            'missing_value_stats': {},
            'standardizations': defaultdict(int),
        }

    def clean_dataset(self, books, verbose=True):
        """
        Apply all cleaning steps to the dataset.

        Args:
            books: List of book dictionaries
            verbose: Print cleaning progress

        Returns:
            Cleaned list of books
        """
        if verbose:
            print("Starting data cleaning...")
            print(f"Initial dataset size: {len(books)} books\n")

        # 1. Remove duplicates
        books = self.remove_duplicates(books, verbose)

        # 2. Validate and standardize data
        books = self.validate_and_standardize(books, verbose)

        # 3. Clean categorical data
        books = self.clean_categorical_data(books, verbose)

        # 4. Add derived fields
        books = self.add_derived_fields(books, verbose)

        # 5. Detect outliers
        self.detect_outliers(books, verbose)

        # 6. Calculate missing value statistics
        self.calculate_missing_stats(books)

        if verbose:
            print(f"\nFinal dataset size: {len(books)} books")
            print("Data cleaning complete!")

        return books

    def remove_duplicates(self, books, verbose=True):
        """Remove duplicate book editions, keeping the one with most ratings."""
        if verbose:
            print("Step 1: Removing duplicate editions...")

        def normalize_title(title):
            """Normalize title for comparison."""
            if not title:
                return ""
            title = title.lower()
            # Remove content in parentheses
            title = re.sub(r'\([^)]*\)', '', title)
            # Remove edition info
            patterns = [
                r'\s*-?\s*kindle edition.*',
                r'\s*-?\s*paperback.*',
                r'\s*-?\s*hardcover.*',
                r'\s*-?\s*mass market.*',
                r'\s*-?\s*ebook.*',
                r'\s*-?\s*audiobook.*',
            ]
            for pattern in patterns:
                title = re.sub(pattern, '', title, flags=re.IGNORECASE)
            return ' '.join(title.split()).strip()

        # Group books by (normalized_title, author)
        book_groups = defaultdict(list)
        for book in books:
            if book.get('title') and book.get('author'):
                key = (normalize_title(book['title']), book['author'].lower())
                book_groups[key].append(book)

        # Keep the book with most ratings from each group
        deduplicated = []
        for key, group in book_groups.items():
            if len(group) == 1:
                deduplicated.append(group[0])
            else:
                # Keep the one with most ratings
                best_book = max(group, key=lambda b: b.get('rating_count', 0))
                deduplicated.append(best_book)
                self.cleaning_log['duplicates_removed'] += len(group) - 1

        if verbose:
            print(f"  Removed {self.cleaning_log['duplicates_removed']} duplicate editions")

        return deduplicated

    def validate_and_standardize(self, books, verbose=True):
        """Validate and standardize numerical fields."""
        if verbose:
            print("\nStep 2: Validating and standardizing data...")

        current_year = datetime.now().year

        for book in books:
            # Validate publication year
            if book.get('published_year'):
                year = book['published_year']
                if year < 0 or year > current_year + 1:
                    book['published_year'] = None
                    self.cleaning_log['invalid_years_fixed'] += 1

            # Validate original publication year
            if book.get('original_publication_year'):
                year = book['original_publication_year']
                if year < 0 or year > current_year + 1:
                    book['original_publication_year'] = None
                    self.cleaning_log['invalid_years_fixed'] += 1

            # Validate average rating (should be 0-5)
            if book.get('average_rating'):
                rating = book['average_rating']
                if rating < 0 or rating > 5:
                    book['average_rating'] = None
                    self.cleaning_log['invalid_ratings_fixed'] += 1

            # Validate page count (reasonable range: 1-10000)
            if book.get('page_count'):
                pages = book['page_count']
                if pages <= 0 or pages > 10000:
                    book['page_count'] = None
                    self.cleaning_log['invalid_pages_fixed'] += 1

            # Ensure rating_count is positive
            if book.get('rating_count') and book['rating_count'] < 0:
                book['rating_count'] = 0

            # Ensure num_voters is positive
            if book.get('num_voters') and book['num_voters'] < 0:
                book['num_voters'] = 0

            # Ensure score is positive
            if book.get('score') and book['score'] < 0:
                book['score'] = 0

        if verbose:
            print(f"  Fixed {self.cleaning_log['invalid_years_fixed']} invalid years")
            print(f"  Fixed {self.cleaning_log['invalid_ratings_fixed']} invalid ratings")
            print(f"  Fixed {self.cleaning_log['invalid_pages_fixed']} invalid page counts")

        return books

    def clean_categorical_data(self, books, verbose=True):
        """Clean and standardize categorical fields."""
        if verbose:
            print("\nStep 3: Cleaning categorical data...")

        for book in books:
            # Standardize author names
            if book.get('author'):
                # Remove extra whitespace
                book['author'] = ' '.join(book['author'].split())
                self.cleaning_log['standardizations']['author'] += 1

            # Standardize genres
            if book.get('genres'):
                genres = [g.strip() for g in book['genres'].split(',')]
                # Remove duplicates and empty strings
                genres = list(dict.fromkeys([g for g in genres if g]))
                book['genres'] = ', '.join(genres)
                self.cleaning_log['standardizations']['genres'] += 1

            # Standardize language
            if book.get('language'):
                lang = book['language'].strip()
                # Common language standardizations
                lang_map = {
                    'english': 'English',
                    'eng': 'English',
                    'en': 'English',
                    'spanish': 'Spanish',
                    'french': 'French',
                    'german': 'German',
                    'chinese': 'Chinese',
                    'japanese': 'Japanese',
                }
                book['language'] = lang_map.get(lang.lower(), lang)
                self.cleaning_log['standardizations']['language'] += 1

            # Clean format
            if book.get('format'):
                fmt = book['format'].strip()
                # Standardize common formats
                fmt_map = {
                    'hardcover': 'Hardcover',
                    'paperback': 'Paperback',
                    'mass market paperback': 'Mass Market Paperback',
                    'kindle edition': 'Kindle',
                    'ebook': 'eBook',
                    'audiobook': 'Audiobook',
                }
                book['format'] = fmt_map.get(fmt.lower(), fmt)
                self.cleaning_log['standardizations']['format'] += 1

            # Clean description
            if book.get('description'):
                # Remove extra whitespace
                desc = ' '.join(book['description'].split())
                book['description'] = desc
                self.cleaning_log['standardizations']['description'] += 1

            # Clean characters and places
            for field in ['characters', 'places', 'awards']:
                if book.get(field):
                    items = [item.strip() for item in book[field].split(',')]
                    items = list(dict.fromkeys([item for item in items if item]))
                    book[field] = ', '.join(items)
                    self.cleaning_log['standardizations'][field] += 1

        if verbose:
            print(f"  Standardized author names: {self.cleaning_log['standardizations']['author']}")
            print(f"  Cleaned genres: {self.cleaning_log['standardizations']['genres']}")
            print(f"  Standardized languages: {self.cleaning_log['standardizations']['language']}")

        return books

    def add_derived_fields(self, books, verbose=True):
        """Calculate and add derived fields."""
        if verbose:
            print("\nStep 4: Adding derived fields...")

        for book in books:
            # Calculate publication decade
            year = book.get('published_year') or book.get('original_publication_year')
            if year and year > 0:
                book['publication_decade'] = (year // 10) * 10
                book['publication_century'] = (year // 100) * 100
            else:
                book['publication_decade'] = None
                book['publication_century'] = None

            # Calculate popularity score (weighted combination of ratings and score)
            rating_count = book.get('rating_count', 0)
            avg_rating = book.get('average_rating', 0)
            score = book.get('score', 0)

            if rating_count > 0 and avg_rating > 0:
                # Normalize and combine metrics
                # Higher weight for books with more ratings
                rating_weight = min(rating_count / 1000, 100)  # Cap at 100
                book['popularity_index'] = (avg_rating * rating_weight * 0.7) + (score * 0.3)
            else:
                book['popularity_index'] = score

            # Calculate rating reliability (based on number of ratings)
            if rating_count > 0:
                if rating_count >= 10000:
                    book['rating_reliability'] = 'High'
                elif rating_count >= 1000:
                    book['rating_reliability'] = 'Medium'
                else:
                    book['rating_reliability'] = 'Low'
            else:
                book['rating_reliability'] = 'No Data'

            # Calculate book length category
            pages = book.get('page_count')
            if pages:
                if pages < 200:
                    book['length_category'] = 'Short'
                elif pages < 400:
                    book['length_category'] = 'Medium'
                elif pages < 600:
                    book['length_category'] = 'Long'
                else:
                    book['length_category'] = 'Very Long'
            else:
                book['length_category'] = 'Unknown'

            # Calculate genre count
            if book.get('genres'):
                book['genre_count'] = len([g for g in book['genres'].split(',') if g.strip()])
            else:
                book['genre_count'] = 0

            # Ensure award_count is set
            if not book.get('award_count'):
                if book.get('awards'):
                    book['award_count'] = len([a for a in book['awards'].split(',') if a.strip()])
                else:
                    book['award_count'] = 0

        if verbose:
            print(f"  Added publication decade/century groupings")
            print(f"  Calculated popularity index for all books")
            print(f"  Added rating reliability categories")
            print(f"  Added book length categories")

        return books

    def detect_outliers(self, books, verbose=True):
        """Detect statistical outliers in the dataset."""
        if verbose:
            print("\nStep 5: Detecting outliers...")

        # Collect numerical data
        ratings = [b['average_rating'] for b in books if b.get('average_rating')]
        rating_counts = [b['rating_count'] for b in books if b.get('rating_count')]
        pages = [b['page_count'] for b in books if b.get('page_count')]

        def find_outliers(data, field_name):
            """Find outliers using IQR method."""
            if len(data) < 4:
                return []

            sorted_data = sorted(data)
            q1_idx = len(sorted_data) // 4
            q3_idx = 3 * len(sorted_data) // 4
            q1 = sorted_data[q1_idx]
            q3 = sorted_data[q3_idx]
            iqr = q3 - q1

            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr

            outliers = []
            for book in books:
                value = book.get(field_name)
                if value and (value < lower_bound or value > upper_bound):
                    outliers.append({
                        'title': book.get('title'),
                        'field': field_name,
                        'value': value,
                        'bounds': (lower_bound, upper_bound)
                    })

            return outliers

        # Detect outliers
        if ratings:
            outliers = find_outliers(ratings, 'average_rating')
            self.cleaning_log['outliers_detected'].extend(outliers)

        if rating_counts:
            outliers = find_outliers(rating_counts, 'rating_count')
            self.cleaning_log['outliers_detected'].extend(outliers)

        if pages:
            outliers = find_outliers(pages, 'page_count')
            self.cleaning_log['outliers_detected'].extend(outliers)

        # Detect suspicious combinations (high rating with very few ratings)
        for book in books:
            rating = book.get('average_rating', 0)
            count = book.get('rating_count', 0)

            if rating >= 4.8 and count < 100:
                self.cleaning_log['outliers_detected'].append({
                    'title': book.get('title'),
                    'field': 'suspicious_rating',
                    'value': f"{rating} with only {count} ratings",
                    'bounds': 'N/A'
                })

        if verbose:
            print(f"  Detected {len(self.cleaning_log['outliers_detected'])} outliers")

        return books

    def calculate_missing_stats(self, books):
        """Calculate statistics on missing values."""
        total = len(books)
        fields = [
            'published_year', 'original_publication_year', 'page_count',
            'language', 'format', 'publisher', 'genres', 'series',
            'awards', 'characters', 'places', 'isbn', 'description'
        ]

        for field in fields:
            missing = sum(1 for b in books if not b.get(field))
            self.cleaning_log['missing_value_stats'][field] = {
                'missing_count': missing,
                'missing_percentage': (missing / total * 100) if total > 0 else 0,
                'present_count': total - missing
            }

    def generate_report(self, output_file='data_cleaning_report.txt'):
        """Generate a detailed cleaning report."""
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("DATA CLEANING REPORT\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 80 + "\n\n")

            # Duplicates
            f.write("1. DUPLICATE REMOVAL\n")
            f.write("-" * 80 + "\n")
            f.write(f"Duplicate editions removed: {self.cleaning_log['duplicates_removed']}\n\n")

            # Validation fixes
            f.write("2. DATA VALIDATION\n")
            f.write("-" * 80 + "\n")
            f.write(f"Invalid years fixed: {self.cleaning_log['invalid_years_fixed']}\n")
            f.write(f"Invalid ratings fixed: {self.cleaning_log['invalid_ratings_fixed']}\n")
            f.write(f"Invalid page counts fixed: {self.cleaning_log['invalid_pages_fixed']}\n\n")

            # Standardizations
            f.write("3. DATA STANDARDIZATION\n")
            f.write("-" * 80 + "\n")
            for field, count in self.cleaning_log['standardizations'].items():
                f.write(f"{field.capitalize()}: {count} records standardized\n")
            f.write("\n")

            # Missing values
            f.write("4. MISSING VALUE STATISTICS\n")
            f.write("-" * 80 + "\n")
            for field, stats in sorted(self.cleaning_log['missing_value_stats'].items()):
                f.write(f"{field}:\n")
                f.write(f"  Present: {stats['present_count']}\n")
                f.write(f"  Missing: {stats['missing_count']} ({stats['missing_percentage']:.1f}%)\n")
            f.write("\n")

            # Outliers
            f.write("5. OUTLIERS DETECTED\n")
            f.write("-" * 80 + "\n")
            f.write(f"Total outliers: {len(self.cleaning_log['outliers_detected'])}\n\n")

            if self.cleaning_log['outliers_detected']:
                f.write("Sample outliers (first 20):\n")
                for outlier in self.cleaning_log['outliers_detected'][:20]:
                    f.write(f"  - {outlier['title']}: {outlier['field']} = {outlier['value']}\n")

            f.write("\n" + "=" * 80 + "\n")
            f.write("END OF REPORT\n")
            f.write("=" * 80 + "\n")

        print(f"\nCleaning report saved to {output_file}")


def clean_goodreads_data(input_file='goodreads_books.json',
                         output_file='goodreads_books_cleaned.json',
                         report_file='data_cleaning_report.txt',
                         verbose=True):
    """
    Clean Goodreads book data from a JSON file.

    Args:
        input_file: Path to input JSON file
        output_file: Path to output cleaned JSON file
        report_file: Path to cleaning report
        verbose: Print progress messages

    Returns:
        List of cleaned books
    """
    # Load data
    if verbose:
        print(f"Loading data from {input_file}...")

    with open(input_file, 'r', encoding='utf-8') as f:
        books = json.load(f)

    if verbose:
        print(f"Loaded {len(books)} books\n")

    # Clean data
    cleaner = DataCleaner()
    cleaned_books = cleaner.clean_dataset(books, verbose=verbose)

    # Save cleaned data
    if verbose:
        print(f"\nSaving cleaned data to {output_file}...")

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(cleaned_books, f, indent=2, ensure_ascii=False)

    # Generate report
    cleaner.generate_report(report_file)

    if verbose:
        print(f"Cleaning complete! Cleaned dataset: {len(cleaned_books)} books")

    return cleaned_books


if __name__ == "__main__":
    # Run data cleaning
    cleaned_books = clean_goodreads_data(
        input_file='goodreads_books.json',
        output_file='goodreads_books_cleaned.json',
        report_file='data_cleaning_report.txt',
        verbose=True
    )

    print("\n" + "=" * 80)
    print("Data cleaning completed successfully!")
    print("=" * 80)
