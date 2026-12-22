"""
Hardcover GraphQL API Scraper
Collects book data, user activities, and reviews from Hardcover API
"""

import requests
import json
import time
import os
from dotenv import load_dotenv
import pandas as pd

# Load environment variables
load_dotenv()

class HardcoverScraper:
    def __init__(self, api_token=None):
        self.api_url = "https://api.hardcover.app/v1/graphql"
        self.api_token = api_token or os.getenv('HARDCOVER_API_TOKEN')
        self.headers = {
            'Authorization': f'Bearer {self.api_token}',
            'Content-Type': 'application/json',
            'User-Agent': 'Hardcover-Data-Analysis-Project'
        }
        self.rate_limit_delay = 1  # seconds between requests (60 req/min limit)

    def query(self, graphql_query, variables=None):
        """Execute a GraphQL query"""
        payload = {
            'query': graphql_query,
            'variables': variables or {}
        }

        try:
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            time.sleep(self.rate_limit_delay)  # Rate limiting
            result = response.json()

            # Check for GraphQL errors
            if 'errors' in result:
                print(f"GraphQL errors: {result['errors']}")
                return None

            return result
        except requests.exceptions.RequestException as e:
            print(f"Error making request: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Response status: {e.response.status_code}")
                print(f"Response body: {e.response.text}")
            return None

    def search_books(self, query_text, limit=50, offset=0):
        """Search for books by title, author, or keywords"""
        query = """
        query SearchBooks($query: String!, $limit: Int!, $offset: Int!) {
            books(
                where: {
                    _or: [
                        {title: {_ilike: $query}},
                        {contributions: {author: {name: {_ilike: $query}}}}
                    ]
                },
                limit: $limit,
                offset: $offset,
                order_by: {users_count: desc}
            ) {
                id
                title
                description
                pages
                release_year
                users_count
                ratings_count
                rating
                contributions {
                    author {
                        id
                        name
                    }
                }
                editions {
                    id
                    pages
                    release_year
                    publisher {
                        name
                    }
                }
            }
        }
        """

        variables = {
            'query': f'%{query_text}%',
            'limit': limit,
            'offset': offset
        }

        return self.query(query, variables)

    def get_popular_books(self, limit=100):
        """Get most popular books by user count"""
        query = """
        query GetPopularBooks($limit: Int!) {
            books(
                limit: $limit,
                order_by: {users_count: desc},
                where: {ratings_count: {_gte: 10}}
            ) {
                id
                title
                description
                pages
                release_year
                users_count
                ratings_count
                rating
                contributions {
                    author {
                        id
                        name
                    }
                }
            }
        }
        """

        variables = {'limit': limit}
        return self.query(query, variables)

    def get_user_books(self, user_id, status_id=None, limit=100):
        """Get books from a user's library
        status_id: 1=Want to Read, 2=Currently Reading, 3=Finished, 4=DNF
        """
        query = """
        query GetUserBooks($userId: Int!, $statusId: Int, $limit: Int!) {
            user_books(
                where: {
                    user_id: {_eq: $userId},
                    status_id: {_eq: $statusId}
                },
                limit: $limit,
                order_by: {created_at: desc}
            ) {
                id
                status_id
                rating
                created_at
                updated_at
                book {
                    id
                    title
                    pages
                    release_year
                    rating
                    ratings_count
                }
            }
        }
        """

        variables = {
            'userId': user_id,
            'statusId': status_id,
            'limit': limit
        }

        return self.query(query, variables)

    def get_recent_activities(self, limit=100):
        """Get recent user activities (reviews, ratings, status updates)"""
        query = """
        query GetRecentActivities($limit: Int!) {
            activities(
                limit: $limit,
                order_by: {created_at: desc}
            ) {
                id
                created_at
                activity_type
                user {
                    id
                    name
                }
                book {
                    id
                    title
                    rating
                    pages
                }
            }
        }
        """

        variables = {'limit': limit}
        return self.query(query, variables)

    def get_book_details(self, book_id):
        """Get detailed information about a specific book"""
        query = """
        query GetBookDetails($bookId: Int!) {
            books_by_pk(id: $bookId) {
                id
                title
                description
                pages
                release_year
                rating
                ratings_count
                users_count
                image
                contributions {
                    author {
                        id
                        name
                        books_count
                    }
                }
                editions {
                    id
                    title
                    pages
                    release_year
                    publisher {
                        id
                        name
                    }
                }
            }
        }
        """

        variables = {'bookId': book_id}
        return self.query(query, variables)

    def save_to_csv(self, data, filename):
        """Save data to CSV file"""
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False, encoding='utf-8')
        print(f"Data saved to {filename}")
        return df


def main():
    """Example usage"""
    scraper = HardcoverScraper()

    # Example: Get popular books
    print("Fetching popular books...")
    result = scraper.get_popular_books(limit=50)

    if result and 'data' in result:
        books = result['data']['books']
        print(f"Retrieved {len(books)} books")

        # Process and save data
        books_data = []
        for book in books:
            books_data.append({
                'id': book['id'],
                'title': book['title'],
                'pages': book.get('pages'),
                'release_year': book.get('release_year'),
                'rating': book.get('rating'),
                'ratings_count': book.get('ratings_count'),
                'users_count': book.get('users_count'),
                'authors': ', '.join([contrib['author']['name'] for contrib in book.get('contributions', [])]),
                'description': book.get('description', '')[:200] if book.get('description') else ''
            })

        scraper.save_to_csv(books_data, 'hardcover_books.csv')
    else:
        print("Failed to retrieve data. Check your API token.")


if __name__ == "__main__":
    main()
