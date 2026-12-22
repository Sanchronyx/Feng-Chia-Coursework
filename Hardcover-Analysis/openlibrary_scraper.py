"""
OpenLibrary REST API Scraper
Demonstrates traditional data collection from REST/JSON APIs
Different from GraphQL - uses simple HTTP GET requests with JSON responses
"""

import requests
import pandas as pd
import time


class OpenLibraryScraper:
    """Scraper using OpenLibrary's REST JSON API"""

    def __init__(self):
        self.base_url = "https://openlibrary.org"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Educational Data Analysis Project'
        })

    def scrape_subject(self, subject, limit=100):
        """
        Scrape books from a subject using JSON endpoint
        Example: https://openlibrary.org/subjects/fiction.json
        """
        url = f"{self.base_url}/subjects/{subject}.json?limit={limit}"

        try:
            print(f"Fetching: {url}")
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            time.sleep(1)  # Be polite - 1 second delay

            data = response.json()
            works = data.get('works', [])

            print(f"  Found {len(works)} books for subject '{subject}'")

            books = []
            for work in works:
                book = {
                    'title': work.get('title', ''),
                    'authors': ', '.join([a.get('name', '') for a in work.get('authors', [])]) or 'Unknown',
                    'release_year': work.get('first_publish_year'),
                    'edition_count': work.get('edition_count'),
                    'url': f"{self.base_url}{work['key']}" if 'key' in work else ''
                }
                books.append(book)

            return books

        except Exception as e:
            print(f"Error fetching {url}: {e}")
            return []

    def scrape_multiple_subjects(self, subjects, books_per_subject=50):
        """Scrape books from multiple subject categories"""
        all_books = []

        print(f"\n{'='*70}")
        print(f"OPENLIBRARY REST API SCRAPER")
        print(f"{'='*70}\n")
        print(f"Method: REST JSON API (GET requests)")
        print(f"Subjects: {subjects}")
        print(f"Books per subject: {books_per_subject}")
        print(f"{'='*70}\n")

        for subject in subjects:
            print(f"\nScraping subject: '{subject}'")
            print(f"{'-'*70}")

            books = self.scrape_subject(subject, limit=books_per_subject)
            all_books.extend(books)

        print(f"\n{'='*70}")
        print(f"SCRAPING COMPLETE - Collected {len(all_books)} books")
        print(f"{'='*70}\n")

        return all_books

    def save_to_csv(self, books, filename='openlibrary_scraped.csv'):
        """Save scraped books to CSV"""
        if not books:
            print("No books to save!")
            return None

        df = pd.DataFrame(books)
        df = df.drop_duplicates(subset=['title'], keep='first')
        df.to_csv(filename, index=False, encoding='utf-8')

        print(f"[SAVED] {filename}")
        print(f"  Records: {len(df)}")
        print(f"  Columns: {list(df.columns)}")
        return df


def main():
    """Run OpenLibrary scraper"""
    scraper = OpenLibraryScraper()

    # Define subjects to scrape
    subjects = ['fiction', 'science_fiction', 'fantasy', 'history', 'biography']

    # Scrape books
    books = scraper.scrape_multiple_subjects(
        subjects=subjects[:3],  # First 3 subjects
        books_per_subject=100
    )

    # Save to CSV
    if books:
        df = scraper.save_to_csv(books, 'openlibrary_scraped.csv')

        if df is not None and len(df) > 0:
            # Show sample
            print("\n" + "="*70)
            print("SAMPLE DATA (first 5 books):")
            print("="*70)
            print(df.head().to_string())

            # Show statistics
            print("\n" + "="*70)
            print("DATASET STATISTICS:")
            print("="*70)
            print(f"Total books: {len(df)}")

            if 'release_year' in df.columns and df['release_year'].notna().any():
                print(f"Year range: {int(df['release_year'].min())} - {int(df['release_year'].max())}")

            if 'edition_count' in df.columns:
                print(f"Average editions per book: {df['edition_count'].mean():.1f}")

            print(f"\nTop 5 authors by book count:")
            author_counts = df['authors'].value_counts().head(5)
            for author, count in author_counts.items():
                print(f"  {author}: {count} books")


if __name__ == "__main__":
    main()
