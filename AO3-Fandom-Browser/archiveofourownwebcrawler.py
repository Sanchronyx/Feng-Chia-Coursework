import requests
from bs4 import BeautifulSoup
import time
import re
import csv
import json
from typing import List, Dict, Tuple
from urllib.parse import urljoin, quote

class AO3AnimeMangaCrawler:
    def __init__(self):
        self.base_url = "https://archiveofourown.org"
        self.anime_manga_url = "https://archiveofourown.org/media/Anime%20%2Aa%2A%20Manga/fandoms"
        self.media_page_url = "https://archiveofourown.org/media"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.fandoms_data = []

    def get_page(self, url: str) -> BeautifulSoup:
        """Fetch and parse a webpage with rate limiting."""
        try:
            time.sleep(2)  # Rate limiting - be respectful to AO3 servers
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except requests.RequestException as e:
            print(f"Error fetching {url}: {e}")
            return None

    def extract_work_count(self, text: str) -> int:
        """Extract work count from text like 'Fandom Name (1234)' or 'Fandom Name(1234)'."""
        # Look for numbers in parentheses - handle both with and without commas
        # Pattern: (123456) or (123,456)
        match = re.search(r'\((\d+(?:,\d{3})*)\)', text)
        if match:
            return int(match.group(1).replace(',', ''))

        # Also try to find large numbers without parentheses as backup
        match = re.search(r'(\d{4,})', text)  # 4+ digits without parentheses
        if match:
            return int(match.group(1).replace(',', ''))

        return 0

    def scrape_fandoms_page(self) -> List[Dict]:
        """Scrape all anime/manga fandoms from the complete page."""
        print("Fetching complete anime/manga fandoms page...")

        soup = self.get_page(self.anime_manga_url)
        if not soup:
            print("Failed to fetch fandoms page")
            return []

        all_fandoms = []

        # Find all list items that contain fandom information
        # The page contains the full alphabetical list in a single response
        list_items = soup.find_all('li')

        print(f"Processing {len(list_items)} list items...")

        for li in list_items:
            try:
                # Look for anchor tags within the list item
                link = li.find('a')
                if not link:
                    continue

                # Get the fandom name from the link text
                fandom_name = link.get_text(strip=True)

                # Skip navigation links (they usually don't have work counts)
                if not fandom_name or len(fandom_name) < 2:
                    continue

                # Get the full text of the list item to extract work count
                full_text = li.get_text(strip=True)

                # Extract work count using regex - look for number in parentheses
                work_count = self.extract_work_count(full_text)

                # Debug major fandoms
                if 'My Hero Academia' in fandom_name or 'Boku no Hero' in fandom_name or 'ヒーローアカデミア' in fandom_name:
                    print(f"DEBUG: Found MHA - Name: {fandom_name[:50]}...")
                    print(f"DEBUG: Full text: {full_text}")
                    print(f"DEBUG: Work count extracted: {work_count}")

                if 'Naruto' in fandom_name:
                    print(f"DEBUG: Found Naruto - Name: {fandom_name[:50]}...")
                    print(f"DEBUG: Full text: {full_text}")
                    print(f"DEBUG: Work count extracted: {work_count}")

                if 'Bleach' in fandom_name:
                    print(f"DEBUG: Found Bleach - Name: {fandom_name[:50]}...")
                    print(f"DEBUG: Full text: {full_text}")
                    print(f"DEBUG: Work count extracted: {work_count}")

                # Get the URL for the fandom
                fandom_url = link.get('href', '')
                if fandom_url:
                    fandom_url = urljoin(self.base_url, fandom_url)

                # Only add if we found a work count (filters out navigation items)
                if work_count > 0:
                    # Check if we already have this fandom (avoid duplicates)
                    existing = next((f for f in all_fandoms if f['name'] == fandom_name), None)
                    if not existing:
                        fandom_data = {
                            'name': fandom_name,
                            'work_count': work_count,
                            'url': fandom_url
                        }

                        all_fandoms.append(fandom_data)

                        # Print progress for major fandoms
                        if work_count > 10000:
                            try:
                                print(f"MAJOR FANDOM: {fandom_name} ({work_count:,} works)")
                            except UnicodeEncodeError:
                                print(f"MAJOR FANDOM: [Unicode name] ({work_count:,} works)")
                        elif len(all_fandoms) % 500 == 0:
                            try:
                                print(f"Progress: {len(all_fandoms)} fandoms found...")
                            except UnicodeEncodeError:
                                pass

            except Exception as e:
                continue

        print(f"Total fandoms found: {len(all_fandoms)}")
        return all_fandoms

    def scrape_top_fandoms_from_media_page(self) -> List[Dict]:
        """Scrape top anime/manga fandoms from the main media page."""
        print("Fetching top fandoms from media page...")
        soup = self.get_page(self.media_page_url)

        if not soup:
            print("Failed to fetch media page")
            return []

        top_fandoms = []

        # Look for the anime/manga section
        anime_manga_section = None
        headings = soup.find_all(['h3', 'h4'])

        for heading in headings:
            if heading and 'anime' in heading.get_text().lower() and 'manga' in heading.get_text().lower():
                anime_manga_section = heading.parent
                break

        if not anime_manga_section:
            print("Could not find anime/manga section on media page")
            return []

        # Find fandom links in this section
        links = anime_manga_section.find_all('a')

        for link in links:
            try:
                # Skip the "All Anime & Manga..." link
                if 'all' in link.get_text().lower():
                    continue

                # Get fandom name
                fandom_name = link.get_text(strip=True)

                # Look for work count in surrounding text
                parent = link.parent
                if parent:
                    parent_text = parent.get_text(strip=True)
                    work_count = self.extract_work_count(parent_text)

                    if work_count > 0:
                        fandom_url = link.get('href', '')
                        if fandom_url:
                            fandom_url = urljoin(self.base_url, fandom_url)

                        fandom_data = {
                            'name': fandom_name,
                            'work_count': work_count,
                            'url': fandom_url,
                            'popularity_rank': len(top_fandoms) + 1,
                            'source': 'media_page_top'
                        }

                        top_fandoms.append(fandom_data)
                        try:
                            print(f"Found top fandom: {fandom_name} ({work_count} works)")
                        except UnicodeEncodeError:
                            print(f"Found top fandom: [Unicode name] ({work_count} works)")

            except Exception as e:
                print(f"Error processing media page link: {e}")
                continue

        return top_fandoms

    def get_detailed_fandom_info(self, fandom_data: Dict) -> Dict:
        """Get additional details for a specific fandom."""
        if not fandom_data['url']:
            return fandom_data

        try:
            # Visit the fandom's works page to get more accurate counts
            works_url = fandom_data['url'] + '/works'
            soup = self.get_page(works_url)

            if soup:
                # Look for work count in the heading or pagination
                heading = soup.find('h2', class_='heading')
                if heading:
                    count_text = heading.get_text()
                    match = re.search(r'(\d{1,3}(?:,\d{3})*)', count_text)
                    if match:
                        accurate_count = int(match.group(1).replace(',', ''))
                        fandom_data['accurate_work_count'] = accurate_count

        except Exception as e:
            print(f"Error getting detailed info for {fandom_data['name']}: {e}")

        return fandom_data

    def calculate_popularity_metrics(self, fandoms: List[Dict]) -> List[Dict]:
        """Add popularity metrics to fandom data."""
        # Sort by work count for popularity ranking
        sorted_fandoms = sorted(fandoms, key=lambda x: x['work_count'], reverse=True)

        total_works = sum(f['work_count'] for f in fandoms)

        for i, fandom in enumerate(sorted_fandoms):
            fandom['popularity_rank'] = i + 1
            fandom['work_percentage'] = (fandom['work_count'] / total_works * 100) if total_works > 0 else 0

            # Categorize popularity
            if fandom['work_count'] >= 100000:
                fandom['popularity_tier'] = 'Extremely Popular'
            elif fandom['work_count'] >= 10000:
                fandom['popularity_tier'] = 'Very Popular'
            elif fandom['work_count'] >= 1000:
                fandom['popularity_tier'] = 'Popular'
            elif fandom['work_count'] >= 100:
                fandom['popularity_tier'] = 'Moderate'
            else:
                fandom['popularity_tier'] = 'Niche'

        return sorted_fandoms

    def save_data(self, fandoms: List[Dict], format: str = 'json'):
        """Save scraped data to file."""
        if format == 'json':
            with open('ao3_anime_manga_fandoms.json', 'w', encoding='utf-8') as f:
                json.dump(fandoms, f, indent=2, ensure_ascii=False)

        elif format == 'csv':
            with open('ao3_anime_manga_fandoms.csv', 'w', newline='', encoding='utf-8') as f:
                if fandoms:
                    writer = csv.DictWriter(f, fieldnames=fandoms[0].keys())
                    writer.writeheader()
                    writer.writerows(fandoms)

    def print_summary(self, fandoms: List[Dict]):
        """Print summary statistics."""
        total_fandoms = len(fandoms)
        total_works = sum(f['work_count'] for f in fandoms)
        avg_works = total_works / total_fandoms if total_fandoms > 0 else 0

        print(f"\n=== AO3 Anime/Manga Fandoms Summary ===")
        print(f"Total fandoms found: {total_fandoms}")
        print(f"Total fanfictions: {total_works:,}")
        print(f"Average works per fandom: {avg_works:.1f}")

        print(f"\n=== Top 10 Most Popular Fandoms ===")
        for i, fandom in enumerate(fandoms[:10]):
            print(f"{i+1}. {fandom['name']}: {fandom['work_count']:,} works ({fandom['work_percentage']:.2f}%)")

    def crawl(self, detailed: bool = False, save_format: str = 'json'):
        """Main crawling method."""
        print("Starting AO3 Anime/Manga fandoms crawl...")

        # Scrape top fandoms from media page first
        top_fandoms = self.scrape_top_fandoms_from_media_page()

        # Scrape main fandoms page
        fandoms = self.scrape_fandoms_page()

        # Combine the data, removing duplicates and prioritizing top fandoms
        all_fandoms = {}

        # Add top fandoms first (these have higher priority)
        for fandom in top_fandoms:
            all_fandoms[fandom['name']] = fandom

        # Add fandoms from the full list, but don't overwrite top fandoms
        for fandom in fandoms:
            if fandom['name'] not in all_fandoms:
                all_fandoms[fandom['name']] = fandom
            else:
                # If we have a top fandom with same name but higher count, keep it
                if fandom['work_count'] > all_fandoms[fandom['name']]['work_count']:
                    all_fandoms[fandom['name']] = fandom

        fandoms = list(all_fandoms.values())

        if not fandoms:
            print("No fandoms found. Exiting.")
            return []

        # Get detailed info if requested (slower but more accurate)
        if detailed:
            print(f"\nGetting detailed information for {len(fandoms)} fandoms...")
            for i, fandom in enumerate(fandoms):
                print(f"Processing {i+1}/{len(fandoms)}: {fandom['name']}")
                fandoms[i] = self.get_detailed_fandom_info(fandom)

        # Calculate popularity metrics
        fandoms = self.calculate_popularity_metrics(fandoms)

        # Save data
        self.save_data(fandoms, save_format)
        print(f"\nData saved to ao3_anime_manga_fandoms.{save_format}")

        # Print summary
        self.print_summary(fandoms)

        return fandoms

def main():
    crawler = AO3AnimeMangaCrawler()

    # Crawl with basic info (faster)
    fandoms = crawler.crawl(detailed=False, save_format='json')

    # Also save as CSV for easy viewing
    crawler.save_data(fandoms, 'csv')

    return fandoms

if __name__ == "__main__":
    main()