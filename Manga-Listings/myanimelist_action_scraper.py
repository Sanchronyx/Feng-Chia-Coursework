"""
Scraper for the "Action" genre manga listings on MyAnimeList.net.

This module defines functions that fetch and parse the manga listing pages for the
Action genre at `https://myanimelist.net/manga/genre/1/Action`.

Each page lists multiple titles, including metadata such as the main and alternate
names, type and year, publishing status, volume and chapter counts (if known),
genres, rating score, and member count.  The functions herein allow scraping
multiple pages, returning the results as a list of dictionaries or dataclass
instances.

Notes:
* The MyAnimeList site uses pagination via a `page=N` query parameter.  Page 1 is
  the default; there is a `rel="next"` link in the HTML head to indicate if more
  pages are available.
* The site may respond with recaptcha or cookie consent pages when scraped
  aggressively.  Use polite delays and a proper User‑Agent header.
* This environment blocks outbound HTTP requests, so network calls cannot be
  tested live.  A test harness using an embedded HTML sample is provided.

Example usage:

    from myanimelist_action_scraper import scrape_action_manga
    mangas = scrape_action_manga(max_pages=2)
    for m in mangas[:5]:
        print(m['title'], m['score'], m['members'])
"""

from dataclasses import dataclass, asdict
from typing import List, Optional, Dict, Any
import re
import time

import bs4  # BeautifulSoup
import requests


@dataclass
class MangaRecord:
    """Represent one manga entry from the Action genre listing."""
    title: str
    url: str
    alt_title: Optional[str]
    type: Optional[str]
    year: Optional[int]
    status: Optional[str]
    volumes: Optional[int]
    chapters: Optional[int]
    genres: List[str]
    score: Optional[float]
    members: Optional[int]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def parse_members_count(text: str) -> Optional[int]:
    """Convert a member count string like '779K' or '1.2M' to an integer."""
    text = text.strip()
    multiplier = 1
    if text.endswith('K'):
        multiplier = 1_000
        text = text[:-1]
    elif text.endswith('M'):
        multiplier = 1_000_000
        text = text[:-1]
    try:
        return int(float(text.replace(',', '')) * multiplier)
    except ValueError:
        return None


def parse_volume_chapter(text: str) -> tuple[Optional[int], Optional[int]]:
    """Parse volume and chapter counts from a string like '? vol, ? chp' or '34 vol, 141 chp'."""
    vol = chap = None
    # Example formats: '? vol, ? chp' or '34 vol, 141 chp'
    m = re.search(r"(\d+|\?)\s*vol\s*,\s*(\d+|\?)\s*chp", text)
    if m:
        vol_str, chap_str = m.group(1), m.group(2)
        vol = int(vol_str) if vol_str.isdigit() else None
        chap = int(chap_str) if chap_str.isdigit() else None
    return vol, chap


def parse_manga_element(element: bs4.element.Tag) -> MangaRecord:
    """
    Extract information from one `<div class="seasonal-anime">` element representing a manga entry.

    Args:
        element: BeautifulSoup Tag for the manga card.
    Returns:
        MangaRecord with parsed fields.
    """
    # Title and URL
    title_tag = element.select_one(".title-text .h2_manga_title a")
    if not title_tag:
        raise ValueError("Missing title tag in manga element")
    title = title_tag.get_text(strip=True)
    url = title_tag.get("href")
    # Alternate title (English) may be in <h3 class="h3_manga_subtitle">
    alt_tag = element.select_one(".title-text .h3_manga_subtitle")
    alt_title = alt_tag.get_text(strip=True) if alt_tag else None
    # Info: type and year, status, volumes/chaps
    info_spans = element.select(".prodsrc .info span.item")
    m_type = None
    year = None
    status = None
    vol = None
    chap = None
    if info_spans:
        # First span: e.g., "Manga, 1989"
        first = info_spans[0].get_text(strip=True)
        # Format: "Manga, 1989"
        parts = [p.strip() for p in first.split(',')]
        if parts:
            m_type = parts[0] if parts[0] != '?' else None
        if len(parts) > 1 and parts[1].isdigit():
            year = int(parts[1])
        # Second span: status (Publishing, Finished, etc.)
        if len(info_spans) > 1:
            status_text = info_spans[1].get_text(strip=True)
            status = status_text if status_text != '?' else None
        # Third span: volume and chapter counts
        if len(info_spans) > 2:
            vol_chp_text = info_spans[2].get_text(strip=True)
            vol, chap = parse_volume_chapter(vol_chp_text)
    # Genres
    genres = []
    for g in element.select(".genres-inner span.genre a"):
        genres.append(g.get_text(strip=True))
    # Score and members
    score_tag = element.select_one(".information .scormem-item.score")
    mem_tag = element.select_one(".information .scormem-item.member")
    score = None
    members = None
    if score_tag:
        # The score is the text after the star icon
        score_text = score_tag.get_text(strip=True)
        try:
            score = float(score_text)
        except ValueError:
            score = None
    if mem_tag:
        mem_text = mem_tag.get_text(strip=True)
        members = parse_members_count(mem_text)
    return MangaRecord(
        title=title,
        url=url,
        alt_title=alt_title,
        type=m_type,
        year=year,
        status=status,
        volumes=vol,
        chapters=chap,
        genres=genres,
        score=score,
        members=members,
    )


def fetch_page(url: str, headers: Optional[Dict[str, str]] = None) -> str:
    """Fetch HTML text from a URL with a default User-Agent."""
    default_headers = {
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
    }
    if headers:
        default_headers.update(headers)
    resp = requests.get(url, headers=default_headers, timeout=30)
    resp.raise_for_status()
    return resp.text


def parse_action_manga_page(html: str) -> List[MangaRecord]:
    """
    Parse a single Action genre manga page and return a list of MangaRecord objects.

    Args:
        html: Raw HTML of the page.
    Returns:
        List of MangaRecord entries.
    """
    soup = bs4.BeautifulSoup(html, "html.parser")
    records: List[MangaRecord] = []
    # Each manga card is in a div.seasonal-anime js-seasonal-anime
    cards = soup.select("div.seasonal-anime")
    for card in cards:
        try:
            record = parse_manga_element(card)
        except Exception as exc:
            print(f"Warning: failed to parse manga element: {exc}")
            continue
        records.append(record)
    return records


def find_next_page_url(html: str) -> Optional[str]:
    """Extract the next page URL from the `<link rel="next">` tag in the HTML head."""
    soup = bs4.BeautifulSoup(html, "html.parser")
    next_link = soup.find("link", rel="next")
    if next_link:
        return next_link.get("href")
    return None


def scrape_action_manga(max_pages: int = 1, delay: float = 1.0) -> List[MangaRecord]:
    """
    Scrape the Action manga listings across multiple pages.

    Args:
        max_pages: Maximum number of pages to retrieve (default 1).  Set higher to
                   gather more data.
        delay: Seconds to sleep between requests to avoid stressing the server.
    Returns:
        List of MangaRecord entries.
    """
    base_url = "https://myanimelist.net/manga/genre/1/Action"
    url = base_url
    page_count = 0
    all_records: List[MangaRecord] = []
    while url and page_count < max_pages:
        print(f"Fetching page {page_count + 1}: {url}")
        try:
            html = fetch_page(url)
        except Exception as exc:
            print(f"Error fetching {url}: {exc}")
            break
        page_records = parse_action_manga_page(html)
        if not page_records:
            print("No records parsed from this page; stopping.")
            break
        all_records.extend(page_records)
        # Find next page URL
        url = find_next_page_url(html)
        page_count += 1
        if url:
            time.sleep(delay)
    return all_records


def test_parse_sample():
    """
    Test parser with an embedded sample of HTML containing two manga entries (Berserk and Chainsaw Man).
    This function demonstrates the parsing logic without requiring network access.
    """
    sample_html = """
    <html><body>
    <div class="seasonal-anime js-seasonal-anime">
      <div>
        <div class="title">
          <div class="title-text">
            <h2 class="h2_manga_title"><a href="https://myanimelist.net/manga/2/Berserk" class="link-title">Berserk</a></h2>
          </div>
        </div>
        <div class="prodsrc">
          <div class="info">
            <span class="item">Manga, 1989</span>
            <span class="item publishing">Publishing</span>
            <span class="item"><span class="volume js-volume">?</span> vol, <span class="chapter js-chapter">?</span> chp</span>
          </div>
        </div>
        <div class="genres js-genre">
          <div class="genres-inner js-genre-inner">
            <span class="genre"><a href="/manga/genre/1/Action">Action</a></span>
            <span class="genre"><a href="/manga/genre/2/Adventure">Adventure</a></span>
            <span class="genre"><a href="/manga/genre/8/Drama">Drama</a></span>
          </div>
        </div>
      </div>
      <div class="information ">
        <div class="information-item scormem">
          <div class="scormem-container">
            <div class="scormem-item score" title="Score">
              <i class="fa-regular fa-star mr4"></i>9.47
            </div>
            <div class="scormem-item member" title="Members">
              <i class="fa-solid fa-user mr4"></i>779K
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <div class="seasonal-anime js-seasonal-anime">
      <div>
        <div class="title">
          <div class="title-text">
            <h2 class="h2_manga_title"><a href="https://myanimelist.net/manga/116778/Chainsaw_Man" class="link-title">Chainsaw Man</a></h2>
            <h3 class="h3_manga_subtitle">Chainsaw Man</h3>
          </div>
        </div>
        <div class="prodsrc">
          <div class="info">
            <span class="item">Manga, 2018</span>
            <span class="item publishing">Publishing</span>
            <span class="item"><span class="volume js-volume">?</span> vol, <span class="chapter js-chapter">?</span> chp</span>
          </div>
        </div>
        <div class="genres js-genre">
          <div class="genres-inner js-genre-inner">
            <span class="genre"><a href="/manga/genre/1/Action">Action</a></span>
            <span class="genre"><a href="/manga/genre/2/Adventure">Adventure</a></span>
            <span class="genre"><a href="/manga/genre/8/Drama">Drama</a></span>
          </div>
        </div>
      </div>
      <div class="information ">
        <div class="information-item scormem">
          <div class="scormem-container">
            <div class="scormem-item score" title="Score">
              <i class="fa-regular fa-star mr4"></i>8.69
            </div>
            <div class="scormem-item member" title="Members">
              <i class="fa-solid fa-user mr4"></i>206K
            </div>
          </div>
        </div>
      </div>
    </div>
    </body></html>
    """
    records = parse_action_manga_page(sample_html)
    print(f"Parsed {len(records)} records from sample HTML.")
    for r in records:
        print(r.to_dict())


if __name__ == '__main__':
    # Attempt to fetch one live page; fallback to test sample if network is blocked.
    try:
        records = scrape_action_manga(max_pages=1, delay=1.0)
        print(f"Scraped {len(records)} records from live page.")
        for rec in records[:5]:
            print(rec.to_dict())
    except Exception as exc:
        print(f"Live scraping failed: {exc}")
        print("Running test parse on sample HTML instead.")
        test_parse_sample()