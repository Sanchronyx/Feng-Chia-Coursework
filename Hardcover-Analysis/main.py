"""
HARDCOVER BOOK ANALYSIS PROJECT
Main entry point that runs the complete data analysis pipeline

Assignment: Data Analysis Project
Date: 2025-12-02

This project analyzes book data from Hardcover API:
1. Data Collection (Web Scraping)
2. Data Preprocessing
3. Statistical Analysis and Visualization
"""

import sys
import os


def print_header():
    """Print project header"""
    print("\n" + "=" * 70)
    print("HARDCOVER BOOK ANALYSIS PROJECT")
    print("=" * 70)
    print("\nA comprehensive data analysis project that:")
    print("  1. Scrapes book data from Hardcover GraphQL API")
    print("  2. Stores data in SQLite database")
    print("  3. Preprocesses and engineers features")
    print("  4. Performs statistical analysis")
    print("  5. Generates visualizations and reports")
    print("\n" + "=" * 70)


def print_menu():
    """Display main menu"""
    print("\n" + "=" * 70)
    print("MAIN MENU")
    print("=" * 70)
    print("\n1. Setup Database")
    print("2. Scrape Books from API")
    print("3. Export Data from Database")
    print("4. Run Data Preprocessing")
    print("5. Run Data Analysis")
    print("6. Run Complete Pipeline (3 + 4 + 5)")
    print("7. View Database Statistics")
    print("8. View Project Summary")
    print("0. Exit")
    print("\n" + "=" * 70)


def setup_database():
    """Initialize database"""
    print("\n[1] SETTING UP DATABASE...")
    print("-" * 70)

    from database_setup import DatabaseManager

    try:
        db = DatabaseManager()
        db.create_tables()
        print("\n[OK] Database setup complete!")
        db.get_stats()
    except Exception as e:
        print(f"\n[ERROR] Database setup failed: {e}")


def scrape_books():
    """Scrape books from API"""
    print("\n[2] SCRAPING BOOKS FROM API...")
    print("-" * 70)
    print("\nThis will scrape books from Hardcover and save to database.")
    print("Estimated time: 10-30 minutes")

    confirm = input("\nProceed? (y/n): ").lower()
    if confirm != 'y':
        print("Cancelled.")
        return

    # Import the comprehensive scraper
    from scraper import HardcoverScraper
    from database_setup import DatabaseManager, Book, Author
    import time

    scraper = HardcoverScraper()
    db = DatabaseManager()
    session = db.get_session()

    books_added = 0

    print("\nScraping popular books...")
    for page in range(10):  # Get 1000 books
        print(f"  Page {page + 1}/10...")
        result = scraper.get_popular_books(limit=100)

        if result and 'data' in result:
            for book_data in result['data']['books']:
                try:
                    # Check if book exists
                    book = session.query(Book).filter_by(id=book_data['id']).first()

                    if not book:
                        book = Book(
                            id=book_data['id'],
                            title=book_data['title'],
                            description=book_data.get('description', ''),
                            pages=book_data.get('pages'),
                            release_year=book_data.get('release_year'),
                            rating=book_data.get('rating'),
                            ratings_count=book_data.get('ratings_count'),
                            users_count=book_data.get('users_count'),
                            description_length=len(book_data.get('description', '')) if book_data.get('description') else 0
                        )
                        session.add(book)
                        books_added += 1

                    # Add authors
                    book.authors.clear()
                    for contrib in book_data.get('contributions', []):
                        author_name = contrib['author']['name']
                        author = session.query(Author).filter_by(name=author_name).first()
                        if not author:
                            author = Author(name=author_name)
                            session.add(author)
                            session.flush()
                        if author not in book.authors:
                            book.authors.append(author)

                    session.commit()
                except Exception as e:
                    session.rollback()
                    print(f"    Error saving book: {e}")

        time.sleep(2)  # Rate limiting

    session.close()
    print(f"\n[OK] Scraping complete! Added {books_added} new books.")
    db.get_stats()


def export_data():
    """Export data from database to CSV"""
    print("\n[3] EXPORTING DATA FROM DATABASE...")
    print("-" * 70)

    from query_database import DatabaseQuery

    query = DatabaseQuery()
    df = query.export_to_csv('hardcover_full_dataset.csv')
    query.close()

    print(f"\n[OK] Exported {len(df)} books to hardcover_full_dataset.csv")


def run_preprocessing():
    """Run data preprocessing pipeline"""
    print("\n[4] RUNNING DATA PREPROCESSING...")
    print("-" * 70)

    from data_preprocessing import HardcoverDataPreprocessor

    preprocessor = HardcoverDataPreprocessor('hardcover_full_dataset.csv')
    df_processed = preprocessor.run_full_pipeline()

    print(f"\n[OK] Preprocessing complete!")
    print(f"Output: hardcover_processed.csv ({len(df_processed)} records, {len(df_processed.columns)} features)")


def run_analysis():
    """Run statistical analysis"""
    print("\n[5] RUNNING DATA ANALYSIS...")
    print("-" * 70)

    from data_analysis import HardcoverAnalysis

    analyzer = HardcoverAnalysis('hardcover_processed.csv')
    analyzer.run_full_analysis()

    print("\n[OK] Analysis complete!")


def run_complete_pipeline():
    """Run complete analysis pipeline"""
    print("\n[6] RUNNING COMPLETE PIPELINE...")
    print("=" * 70)

    try:
        export_data()
        run_preprocessing()
        run_analysis()

        print("\n" + "=" * 70)
        print("PIPELINE COMPLETE!")
        print("=" * 70)
        print("\nGenerated files:")
        print("  - hardcover_full_dataset.csv (raw data)")
        print("  - hardcover_processed.csv (processed data)")
        print("  - hardcover_processed_summary.txt")
        print("  - analysis_correlation_heatmap.png")
        print("  - analysis_rating_analysis.png")
        print("  - analysis_temporal_trends.png")
        print("  - analysis_length_analysis.png")
        print("  - analysis_popularity.png")
        print("  - analysis_report.txt")

    except Exception as e:
        print(f"\n[ERROR] Pipeline failed: {e}")


def view_stats():
    """View database statistics"""
    print("\n[7] DATABASE STATISTICS")
    print("-" * 70)

    from database_setup import DatabaseManager

    db = DatabaseManager()
    db.get_stats()

    # Additional stats
    from query_database import DatabaseQuery
    query = DatabaseQuery()
    query.get_stats()
    query.close()


def view_summary():
    """View project summary"""
    print("\n[8] PROJECT SUMMARY")
    print("=" * 70)

    print("\nPROJECT STRUCTURE:")
    print("-" * 70)
    print("\nCore Files:")
    print("  main.py                  - Main entry point (this file)")
    print("  database_setup.py        - Database schema and models")
    print("  scraper.py               - GraphQL API scraper")
    print("  query_database.py        - Database query utilities")
    print("  data_preprocessing.py    - Data preprocessing pipeline")
    print("  data_analysis.py         - Statistical analysis")

    print("\nData Files:")
    print("  hardcover.db             - SQLite database")
    print("  hardcover_full_dataset.csv      - Raw exported data")
    print("  hardcover_processed.csv         - Processed data")

    print("\nOutput Files:")
    print("  analysis_*.png           - Visualization charts")
    print("  analysis_report.txt      - Summary report")

    print("\n" + "=" * 70)
    print("ASSIGNMENT REQUIREMENTS:")
    print("-" * 70)
    print("  [✓] Data Collection (25%)    - Web scraping via GraphQL API")
    print("  [✓] Data Processing (25%)    - Missing values, outliers, features")
    print("  [✓] Data Analysis (50%)      - Statistics, correlations, visualizations")

    # Check if database exists
    if os.path.exists('hardcover.db'):
        from database_setup import DatabaseManager
        db = DatabaseManager()
        stats = db.get_stats()

        print("\n" + "=" * 70)
        print(f"CURRENT DATASET: {stats['books']} books, {stats['authors']} authors")
        print("=" * 70)


def main():
    """Main entry point"""
    print_header()

    while True:
        print_menu()
        choice = input("\nEnter choice: ").strip()

        if choice == '0':
            print("\nExiting...")
            break
        elif choice == '1':
            setup_database()
        elif choice == '2':
            scrape_books()
        elif choice == '3':
            export_data()
        elif choice == '4':
            run_preprocessing()
        elif choice == '5':
            run_analysis()
        elif choice == '6':
            run_complete_pipeline()
        elif choice == '7':
            view_stats()
        elif choice == '8':
            view_summary()
        else:
            print("\n[ERROR] Invalid choice. Please try again.")

        input("\nPress Enter to continue...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user. Exiting...")
    except Exception as e:
        print(f"\n[ERROR] {e}")
        sys.exit(1)
