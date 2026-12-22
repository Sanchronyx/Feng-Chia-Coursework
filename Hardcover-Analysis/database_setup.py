"""
PostgreSQL Database Setup for Hardcover Data
Creates tables and schema for storing book data
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, Text, DateTime, ForeignKey, Table
from sqlalchemy.orm import sessionmaker, relationship, declarative_base
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

Base = declarative_base()

# Association table for many-to-many relationship between books and authors
book_authors = Table('book_authors', Base.metadata,
    Column('book_id', Integer, ForeignKey('books.id'), primary_key=True),
    Column('author_id', Integer, ForeignKey('authors.id'), primary_key=True)
)


class Book(Base):
    __tablename__ = 'books'

    id = Column(Integer, primary_key=True)
    title = Column(String(500), nullable=False)
    description = Column(Text)
    pages = Column(Integer)
    release_year = Column(Integer)
    rating = Column(Float)
    ratings_count = Column(Integer)
    users_count = Column(Integer)
    description_length = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    authors = relationship('Author', secondary=book_authors, back_populates='books')
    editions = relationship('Edition', back_populates='book')

    def __repr__(self):
        return f"<Book(id={self.id}, title='{self.title}')>"


class Author(Base):
    __tablename__ = 'authors'

    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False, unique=True)
    books_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    books = relationship('Book', secondary=book_authors, back_populates='authors')

    def __repr__(self):
        return f"<Author(id={self.id}, name='{self.name}')>"


class Edition(Base):
    __tablename__ = 'editions'

    id = Column(Integer, primary_key=True)
    book_id = Column(Integer, ForeignKey('books.id'))
    title = Column(String(500))
    pages = Column(Integer)
    release_year = Column(Integer)
    publisher_name = Column(String(200))
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    book = relationship('Book', back_populates='editions')

    def __repr__(self):
        return f"<Edition(id={self.id}, book_id={self.book_id})>"


class DatabaseManager:
    def __init__(self, db_url=None):
        """
        Initialize database connection
        db_url format: postgresql://username:password@localhost:5432/database_name
        """
        if db_url is None:
            # Default to local PostgreSQL
            db_url = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@localhost:5432/hardcover')

        self.engine = create_engine(db_url, echo=False)
        self.Session = sessionmaker(bind=self.engine)

    def create_tables(self):
        """Create all tables in the database"""
        Base.metadata.create_all(self.engine)
        print("[OK] Database tables created successfully")

    def drop_tables(self):
        """Drop all tables (use with caution!)"""
        Base.metadata.drop_all(self.engine)
        print("[OK] All tables dropped")

    def get_session(self):
        """Get a new database session"""
        return self.Session()

    def get_stats(self):
        """Get database statistics"""
        session = self.get_session()
        try:
            book_count = session.query(Book).count()
            author_count = session.query(Author).count()
            edition_count = session.query(Edition).count()

            print("\n" + "=" * 50)
            print("DATABASE STATISTICS")
            print("=" * 50)
            print(f"Books: {book_count}")
            print(f"Authors: {author_count}")
            print(f"Editions: {edition_count}")
            print("=" * 50)

            return {
                'books': book_count,
                'authors': author_count,
                'editions': edition_count
            }
        finally:
            session.close()


def main():
    """Setup database and create tables"""
    print("=" * 50)
    print("HARDCOVER DATABASE SETUP")
    print("=" * 50)

    # Check for DATABASE_URL
    db_url = os.getenv('DATABASE_URL')
    if not db_url:
        print("\nNo DATABASE_URL found in .env file.")
        print("Using default: postgresql://postgres:postgres@localhost:5432/hardcover")
        print("\nTo use a custom database, add to .env:")
        print("DATABASE_URL=postgresql://username:password@host:port/database")

    try:
        db = DatabaseManager(db_url)
        print("\n[OK] Connected to database")

        # Create tables
        print("\nCreating tables...")
        db.create_tables()

        # Show stats
        db.get_stats()

        print("\n[OK] Database setup complete!")

    except Exception as e:
        print(f"\n[ERROR] Database setup failed: {e}")
        print("\nMake sure PostgreSQL is installed and running.")
        print("Create the database first:")
        print("  psql -U postgres")
        print("  CREATE DATABASE hardcover;")


if __name__ == "__main__":
    main()
