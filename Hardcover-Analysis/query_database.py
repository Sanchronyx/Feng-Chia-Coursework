"""
Query and explore the Hardcover database
Provides useful queries for data analysis
"""

from database_setup import DatabaseManager, Book, Author, book_authors
from sqlalchemy import func, desc, and_
import pandas as pd


class DatabaseQuery:
    def __init__(self):
        self.db = DatabaseManager()
        self.session = self.db.get_session()

    def get_stats(self):
        """Get overall database statistics"""
        book_count = self.session.query(Book).count()
        author_count = self.session.query(Author).count()

        if book_count == 0:
            print("Database is empty. Run scraper_to_db.py first.")
            return

        avg_rating = self.session.query(func.avg(Book.rating)).scalar()
        avg_pages = self.session.query(func.avg(Book.pages)).scalar()

        print("\n" + "=" * 70)
        print("DATABASE STATISTICS")
        print("=" * 70)
        print(f"Total books: {book_count}")
        print(f"Total authors: {author_count}")
        print(f"Average rating: {avg_rating:.2f}")
        print(f"Average pages: {avg_pages:.0f}")
        print("=" * 70)

    def top_rated_books(self, limit=20, min_ratings=50):
        """Get highest rated books with minimum rating count"""
        books = self.session.query(Book).filter(
            Book.ratings_count >= min_ratings
        ).order_by(
            Book.rating.desc()
        ).limit(limit).all()

        data = []
        for book in books:
            authors = ', '.join([author.name for author in book.authors])
            data.append({
                'title': book.title,
                'authors': authors,
                'rating': round(book.rating, 2),
                'ratings_count': book.ratings_count,
                'year': book.release_year,
                'pages': book.pages
            })

        df = pd.DataFrame(data)
        print(f"\n{'='*70}")
        print(f"TOP {limit} HIGHEST RATED BOOKS (min {min_ratings} ratings)")
        print("="*70)
        print(df.to_string(index=False))

        return df

    def most_popular_books(self, limit=20):
        """Get books with most users"""
        books = self.session.query(Book).order_by(
            Book.users_count.desc()
        ).limit(limit).all()

        data = []
        for book in books:
            authors = ', '.join([author.name for author in book.authors])
            data.append({
                'title': book.title,
                'authors': authors,
                'users': book.users_count,
                'rating': round(book.rating, 2),
                'year': book.release_year
            })

        df = pd.DataFrame(data)
        print(f"\n{'='*70}")
        print(f"TOP {limit} MOST POPULAR BOOKS (by user count)")
        print("="*70)
        print(df.to_string(index=False))

        return df

    def prolific_authors(self, limit=20):
        """Get authors with most books in database"""
        results = self.session.query(
            Author.name,
            func.count(Book.id).label('book_count'),
            func.avg(Book.rating).label('avg_rating')
        ).select_from(Author).join(
            book_authors, Author.id == book_authors.c.author_id
        ).join(
            Book, Book.id == book_authors.c.book_id
        ).group_by(
            Author.id, Author.name
        ).order_by(
            func.count(Book.id).desc()
        ).limit(limit).all()

        data = [{
            'author': name,
            'books': count,
            'avg_rating': round(rating, 2)
        } for name, count, rating in results]

        df = pd.DataFrame(data)
        print(f"\n{'='*70}")
        print(f"TOP {limit} MOST PROLIFIC AUTHORS")
        print("="*70)
        print(df.to_string(index=False))

        return df

    def books_by_decade(self):
        """Analyze books by decade"""
        results = self.session.query(
            (Book.release_year // 10 * 10).label('decade'),
            func.count(Book.id).label('count'),
            func.avg(Book.rating).label('avg_rating'),
            func.avg(Book.pages).label('avg_pages')
        ).filter(
            Book.release_year.isnot(None),
            Book.release_year >= 1900
        ).group_by(
            'decade'
        ).order_by(
            'decade'
        ).all()

        data = [{
            'decade': f"{decade}s",
            'books': count,
            'avg_rating': round(rating, 2),
            'avg_pages': int(pages)
        } for decade, count, rating, pages in results]

        df = pd.DataFrame(data)
        print(f"\n{'='*70}")
        print("BOOKS BY DECADE")
        print("="*70)
        print(df.to_string(index=False))

        return df

    def books_by_length(self):
        """Categorize books by page count"""
        categories = [
            (0, 150, 'Very Short'),
            (151, 300, 'Short'),
            (301, 500, 'Medium'),
            (501, 700, 'Long'),
            (701, 1000, 'Very Long'),
            (1001, 10000, 'Epic')
        ]

        data = []
        for min_pages, max_pages, label in categories:
            count = self.session.query(Book).filter(
                and_(
                    Book.pages >= min_pages,
                    Book.pages <= max_pages
                )
            ).count()

            avg_rating = self.session.query(func.avg(Book.rating)).filter(
                and_(
                    Book.pages >= min_pages,
                    Book.pages <= max_pages
                )
            ).scalar()

            if count > 0:
                data.append({
                    'category': label,
                    'range': f"{min_pages}-{max_pages}",
                    'count': count,
                    'avg_rating': round(avg_rating, 2)
                })

        df = pd.DataFrame(data)
        print(f"\n{'='*70}")
        print("BOOKS BY LENGTH CATEGORY")
        print("="*70)
        print(df.to_string(index=False))

        return df

    def export_to_csv(self, filename='database_export.csv'):
        """Export entire database to CSV for analysis"""
        books = self.session.query(Book).all()

        data = []
        for book in books:
            authors = ', '.join([author.name for author in book.authors])
            data.append({
                'id': book.id,
                'title': book.title,
                'authors': authors,
                'pages': book.pages,
                'release_year': book.release_year,
                'rating': book.rating,
                'ratings_count': book.ratings_count,
                'users_count': book.users_count,
                'description_length': book.description_length
            })

        df = pd.DataFrame(data)
        df.to_csv(filename, index=False, encoding='utf-8')
        print(f"\n[OK] Exported {len(df)} books to {filename}")

        return df

    def search_books(self, keyword, limit=20):
        """Search books by keyword in title or author"""
        books = self.session.query(Book).join(
            Book.authors
        ).filter(
            Book.title.ilike(f'%{keyword}%') | Author.name.ilike(f'%{keyword}%')
        ).limit(limit).all()

        data = []
        for book in books:
            authors = ', '.join([author.name for author in book.authors])
            data.append({
                'title': book.title,
                'authors': authors,
                'rating': round(book.rating, 2),
                'year': book.release_year
            })

        df = pd.DataFrame(data)
        print(f"\n{'='*70}")
        print(f"SEARCH RESULTS FOR '{keyword}' (showing {len(df)} books)")
        print("="*70)
        if len(df) > 0:
            print(df.to_string(index=False))
        else:
            print("No results found.")

        return df

    def close(self):
        """Close database session"""
        self.session.close()


def main():
    """Interactive query interface"""
    query = DatabaseQuery()

    print("=" * 70)
    print("HARDCOVER DATABASE QUERY TOOL")
    print("=" * 70)

    query.get_stats()

    print("\n\nRunning sample queries...\n")

    # Run various queries
    query.top_rated_books(limit=10)
    query.most_popular_books(limit=10)
    query.prolific_authors(limit=10)
    query.books_by_decade()
    query.books_by_length()

    # Export to CSV
    query.export_to_csv('hardcover_full_dataset.csv')

    query.close()

    print("\n" + "=" * 70)
    print("QUERY COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()
