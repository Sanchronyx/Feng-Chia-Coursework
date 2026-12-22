import requests
from bs4 import BeautifulSoup
import re
import time
import csv
import json
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock

def parse_book_element(element):
    """Extracts data from a single book list element."""
    # Title and link
    title_tag = element.find('a', class_='bookTitle')
    if not title_tag:
        return None
    title = title_tag.get_text(strip=True)
    book_url = 'https://www.goodreads.com' + title_tag['href']

    # Author and author URL
    author = None
    author_url = None
    author_tag = element.find('span', itemprop='author')
    if author_tag:
        author_link = author_tag.find('a', class_='authorName')
        if author_link:
            author = author_link.get_text(strip=True)
            author_url = 'https://www.goodreads.com' + author_link.get('href', '')

    # Score (for ranked lists)
    score = None
    num_voters = None
    score_text = element.find('span', class_='smallText uitext')
    if score_text:
        score_full = score_text.get_text()
        m = re.search(r'score:\s*([0-9,]+)', score_full)
        if m:
            score = int(m.group(1).replace(',', ''))
        # Extract number of voters
        m2 = re.search(r'(\d+)\s+people voted', score_full)
        if m2:
            num_voters = int(m2.group(1).replace(',', ''))

    # Rating information
    rating_info = element.find('span', class_='minirating')
    avg_rating = rating_count = None
    if rating_info:
        rating_text = rating_info.get_text(strip=True)
        # Format: "4.29 avg rating — 4,771,481 ratings"
        m = re.search(r'([0-9.]+)\s+avg rating\s+—\s+([0-9,]+)\s+ratings?', rating_text)
        if m:
            avg_rating = float(m.group(1))
            rating_count = int(m.group(2).replace(',', ''))

    # Published year (if available in the text)
    published_year = None
    published_info = element.find('span', class_='greyText smallText')
    if published_info:
        pub_text = published_info.get_text()
        m = re.search(r'published\s+(-?\d{4})', pub_text)
        if m:
            published_year = int(m.group(1))

    # List rank (position on the list)
    rank = None
    rank_span = element.find('span', class_='rankingNumber')
    if rank_span:
        rank_text = rank_span.get_text(strip=True).replace('.', '')
        if rank_text.isdigit():
            rank = int(rank_text)

    return {
        'rank': rank,
        'title': title,
        'author': author,
        'author_url': author_url,
        'score': score,
        'num_voters': num_voters,
        'average_rating': avg_rating,
        'rating_count': rating_count,
        'published_year': published_year,
        'book_url': book_url,
    }

def scrape_book_details(book_url, headers, session=None):
    """Scrapes detailed information from a book's detail page."""
    try:
        requester = session if session else requests
        response = requester.get(book_url, headers=headers, timeout=10)
        if response.status_code != 200:
            print(f"Failed to fetch book details: {book_url}")
            return {}

        soup = BeautifulSoup(response.text, "html.parser")
        details = {}

        # Description (try multiple selectors)
        description = None
        desc_container = soup.find('div', class_='DetailsLayoutRightParagraph')
        if not desc_container:
            desc_container = soup.find('div', {'data-testid': 'description'})
        if not desc_container:
            desc_container = soup.find('div', id='description')
        if desc_container:
            desc_span = desc_container.find('span', class_='Formatted')
            if not desc_span:
                desc_span = desc_container.find('span')
            if desc_span:
                description = desc_span.get_text(strip=True)
            elif desc_container:
                description = desc_container.get_text(strip=True)
        details['description'] = description

        # Genres (from the genre chips)
        genres = []
        genre_buttons = soup.find_all('span', class_='BookPageMetadataSection__genreButton')
        if not genre_buttons:
            genre_buttons = soup.find_all('a', class_='Button--tag')
        for btn in genre_buttons[:5]:  # Limit to top 5 genres
            genre_text = btn.get_text(strip=True)
            if genre_text:
                genres.append(genre_text)
        details['genres'] = ', '.join(genres) if genres else None

        # Number of reviews (separate from ratings)
        review_count = None
        review_link = soup.find('a', {'data-testid': 'reviews'})
        if review_link:
            review_text = review_link.get_text(strip=True)
            m = re.search(r'([\d,]+)\s+reviews?', review_text, re.IGNORECASE)
            if m:
                review_count = int(m.group(1).replace(',', ''))
        details['review_count'] = review_count

        # Page count
        page_count = None
        pages_text = soup.find(string=re.compile(r'\d+\s+pages'))
        if pages_text:
            m = re.search(r'(\d+)\s+pages', pages_text)
            if m:
                page_count = int(m.group(1))
        details['page_count'] = page_count

        # ISBN
        isbn = None
        isbn_meta = soup.find('meta', {'property': 'books:isbn'})
        if isbn_meta:
            isbn = isbn_meta.get('content')
        details['isbn'] = isbn

        # Awards
        awards = []
        award_section = soup.find('div', class_='DetailsLayoutRightParagraph__awards')
        if award_section:
            award_links = award_section.find_all('a')
            for link in award_links[:3]:  # Limit to first 3 awards
                award_text = link.get_text(strip=True)
                if award_text:
                    awards.append(award_text)
        details['awards'] = ', '.join(awards) if awards else None

        # Series information
        series = None
        series_link = soup.find('h3', class_='Text__title3')
        if series_link:
            series_a = series_link.find('a')
            if series_a:
                series = series_a.get_text(strip=True)
        details['series'] = series

        # Original publication year (sometimes different from edition year)
        original_pub = None
        pub_info = soup.find('p', {'data-testid': 'publicationInfo'})
        if pub_info:
            pub_text = pub_info.get_text()
            m = re.search(r'first published\s+.*?(\d{4})', pub_text, re.IGNORECASE)
            if m:
                original_pub = int(m.group(1))
        details['original_publication_year'] = original_pub

        # Language
        language = None
        lang_div = soup.find('div', {'data-testid': 'language'})
        if lang_div:
            language = lang_div.get_text(strip=True)
        details['language'] = language

        # Format (Hardcover, Paperback, etc.)
        book_format = None
        format_div = soup.find('div', {'data-testid': 'format'})
        if format_div:
            book_format = format_div.get_text(strip=True)
        details['format'] = book_format

        # Publisher
        publisher = None
        pub_div = soup.find('div', {'data-testid': 'publisher'})
        if pub_div:
            publisher = pub_div.get_text(strip=True)
        details['publisher'] = publisher

        # Characters (if mentioned)
        characters = []
        char_section = soup.find('div', {'data-testid': 'charactersSection'})
        if char_section:
            char_links = char_section.find_all('a', limit=10)
            for link in char_links:
                char_name = link.get_text(strip=True)
                if char_name:
                    characters.append(char_name)
        details['characters'] = ', '.join(characters) if characters else None

        # Setting/places
        places = []
        place_section = soup.find('div', {'data-testid': 'placesSection'})
        if place_section:
            place_links = place_section.find_all('a', limit=5)
            for link in place_links:
                place_name = link.get_text(strip=True)
                if place_name:
                    places.append(place_name)
        details['places'] = ', '.join(places) if places else None

        # Literary awards count
        award_count = 0
        if details.get('awards'):
            award_count = len(details['awards'].split(','))
        details['award_count'] = award_count

        return details
    except Exception as e:
        print(f"Error scraping book details from {book_url}: {e}")
        return {}

def fetch_book_with_details(book_data, headers, delay, session=None):
    """Fetch details for a single book (used in parallel processing)."""
    try:
        time.sleep(delay)  # Rate limiting
        details = scrape_book_details(book_data['book_url'], headers, session)
        book_data.update(details)
        print(f"  ✓ {book_data['title'][:50]}")
        return book_data
    except Exception as e:
        print(f"  ✗ Error fetching details for {book_data.get('title', 'Unknown')}: {e}")
        return book_data

def scrape_book_list(list_id=1, max_pages=None, delay=0.3, fetch_details=True, max_workers=30, resume_file="scrape_progress.json"):
    """
    Scrape a Goodreads book list.
    Arguments:
        list_id: Goodreads list ID (default: 1 for "Best Books Ever")
        max_pages: number of pages to scrape (None = all pages, each page lists 100 books).
        delay: seconds to wait between requests to avoid hammering the site.
        fetch_details: if True, scrape detailed info from each book's page (uses parallel requests).
        max_workers: number of parallel threads for fetching book details (default: 30).
        resume_file: JSON file to save/resume progress (default: scrape_progress.json).
    Returns:
        list of dictionaries with book data.
    """
    base_url = f"https://www.goodreads.com/list/show/{list_id}"
    headers = {
        # A user-agent helps avoid 403 blocks
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"
    }

    # Create a session with connection pooling for faster requests
    session = requests.Session()
    adapter = requests.adapters.HTTPAdapter(
        pool_connections=max_workers,
        pool_maxsize=max_workers,
        max_retries=3
    )
    session.mount('https://', adapter)
    session.mount('http://', adapter)

    # Load existing progress if available
    all_books = []
    fetched_urls = set()
    start_page = 1

    if os.path.exists(resume_file):
        print(f"\n📂 Found existing progress file: {resume_file}")
        try:
            with open(resume_file, 'r', encoding='utf-8') as f:
                progress_data = json.load(f)
                all_books = progress_data.get('books', [])
                start_page = progress_data.get('last_page', 1) + 1
                fetched_urls = set(book['book_url'] for book in all_books)
            print(f"✓ Loaded {len(all_books)} books from previous session")
            print(f"✓ Resuming from page {start_page}")
        except Exception as e:
            print(f"⚠ Error loading progress file: {e}")
            print("Starting fresh...")

    page = start_page

    while max_pages is None or page <= max_pages:
        url = f"{base_url}?page={page}"
        print(f"\nFetching page {page}: {url}")
        response = session.get(url, headers=headers, timeout=15)
        if response.status_code != 200:
            print(f"Failed to fetch page {page}: status code {response.status_code}")
            break
        soup = BeautifulSoup(response.text, "html.parser")
        # For lists, books are in table rows
        elements = soup.select("tr[itemtype='http://schema.org/Book']")
        if not elements:
            # No book listings; assume we've reached the end.
            print("No more books found on this page.")
            break

        # Parse all books on this page first
        page_books = []
        for elem in elements:
            try:
                data = parse_book_element(elem)
                if data and data['book_url'] not in fetched_urls:
                    page_books.append(data)
                elif data:
                    print(f"  ⏭ Skipping already fetched: {data['title'][:40]}")
            except Exception as e:
                print(f"Error parsing element: {e}")

        print(f"Found {len(page_books)} new books on page {page}")

        # Fetch details in parallel if requested
        if fetch_details and page_books:
            print(f"Fetching details using {max_workers} parallel workers...")
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                # Submit all tasks
                futures = [
                    executor.submit(fetch_book_with_details, book, headers, delay * 0.05, session)
                    for book in page_books
                ]
                # Collect results as they complete
                for future in as_completed(futures):
                    try:
                        result = future.result()
                        all_books.append(result)
                        fetched_urls.add(result['book_url'])
                    except Exception as e:
                        print(f"  ✗ Error in parallel fetch: {e}")
        else:
            all_books.extend(page_books)
            for book in page_books:
                fetched_urls.add(book['book_url'])

        # Save progress after each page
        try:
            with open(resume_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'books': all_books,
                    'last_page': page,
                    'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
                }, f, indent=2, ensure_ascii=False)
            print(f"💾 Progress saved ({len(all_books)} books)")
        except Exception as e:
            print(f"⚠ Error saving progress: {e}")

        page += 1
        time.sleep(delay)  # polite delay between page requests

    return all_books

def deduplicate_books(books):
    """
    Remove duplicate editions of the same book, keeping the one with most ratings.

    Books are considered duplicates if they have:
    - Same title (ignoring case and common differences)
    - Same author

    Args:
        books: List of book dictionaries
    Returns:
        Deduplicated list of books
    """
    from collections import defaultdict

    def normalize_title(title):
        """Normalize title for comparison."""
        # Remove common edition markers
        title = title.lower()
        # Remove content in parentheses like (Paperback), (Mass Market), etc.
        title = re.sub(r'\([^)]*\)', '', title)
        # Remove edition info
        patterns = [
            r'\s*-?\s*kindle edition.*',
            r'\s*-?\s*paperback.*',
            r'\s*-?\s*hardcover.*',
            r'\s*-?\s*mass market.*',
            r'\s*-?\s*ebook.*',
            r'\s*-?\s*audiobook.*',
            r'\s*-?\s*audio cd.*',
        ]
        for pattern in patterns:
            title = re.sub(pattern, '', title, flags=re.IGNORECASE)
        # Remove extra whitespace
        title = ' '.join(title.split())
        return title.strip()

    # Group books by (normalized_title, author)
    book_groups = defaultdict(list)
    for book in books:
        if book.get('title') and book.get('author'):
            key = (normalize_title(book['title']), book['author'].lower())
            book_groups[key].append(book)

    # For each group, keep the book with most ratings
    deduplicated = []
    duplicates_removed = 0

    for key, group in book_groups.items():
        if len(group) == 1:
            deduplicated.append(group[0])
        else:
            # Keep the one with most ratings (most popular edition)
            best_book = max(group, key=lambda b: b.get('rating_count', 0))
            deduplicated.append(best_book)
            duplicates_removed += len(group) - 1

    print(f"\nDeduplication: Removed {duplicates_removed} duplicate editions")
    print(f"Unique books: {len(deduplicated)}")

    return deduplicated

if __name__ == "__main__":
    # Ask user how many pages to fetch
    while True:
        try:
            max_pages_input = input("How many pages do you want to fetch? (each page has ~50 books): ")
            max_pages = int(max_pages_input)
            if max_pages <= 0:
                print("Please enter a positive number.")
                continue
            break
        except ValueError:
            print("Please enter a valid number.")

    # Ask which list to scrape
    print("\nPopular lists:")
    print("  1 - Best Books Ever")
    print("  2 - Best Books of the 21st Century")
    print("  3 - Best Books of the 20th Century")
    print("  Or enter any list ID from goodreads.com/list/show/[ID]")

    while True:
        try:
            list_input = input("\nEnter list ID (default: 1): ").strip()
            list_id = int(list_input) if list_input else 1
            break
        except ValueError:
            print("Please enter a valid number.")

    # Scrape pages with detailed information using parallel processing
    # max_workers=30 means 30 books will be fetched simultaneously
    # This reduces scraping time significantly with optimized settings
    books = scrape_book_list(
        list_id=list_id,
        max_pages=max_pages,
        delay=0.3,  # Optimized delay with connection pooling
        fetch_details=True,
        max_workers=30  # Increased for much faster scraping
    )
    print(f"\n{'='*60}")
    print(f"Scraping Complete! Total books: {len(books)}")
    print(f"{'='*60}")

    # Remove duplicate editions (e.g., paperback, hardcover, kindle of same book)
    books = deduplicate_books(books)

    # Save to CSV
    fieldnames = [
        'rank', 'title', 'author', 'author_url', 'score', 'num_voters',
        'average_rating', 'rating_count', 'review_count',
        'published_year', 'original_publication_year',
        'page_count', 'language', 'format', 'publisher',
        'genres', 'series', 'awards', 'award_count',
        'characters', 'places', 'isbn', 'description', 'book_url'
    ]
    csv_filename = "goodreads_books.csv"
    with open(csv_filename, "w", newline='', encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in books:
            writer.writerow(row)
    print(f"Saved to {csv_filename}")

    # Also save to JSON for easier analysis
    json_filename = "goodreads_books.json"
    with open(json_filename, "w", encoding="utf-8") as f:
        json.dump(books, f, indent=2, ensure_ascii=False)
    print(f"Saved to {json_filename}")
