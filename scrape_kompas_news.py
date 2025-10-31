import requests
from bs4 import BeautifulSoup
import time
import csv
from typing import List, Dict
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def get_news_urls_from_page(query: str, page: int) -> List[str]:
    """
    Scrape news URLs from a single page of Kompas search results.

    Args:
        query: Search query string
        page: Page number to scrape

    Returns:
        List of news article URLs
    """
    url = f"https://search.kompas.com/search?q={query}&page={page}"

    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')

        # Find all article items with class "article-link"
        article_links = soup.find_all('a', class_='article-link')

        urls = []
        for link in article_links:
            href = link.get('href')
            if href:
                urls.append(href)

        logger.info(f"Page {page}: Found {len(urls)} URLs")
        return urls

    except requests.RequestException as e:
        logger.error(f"Error fetching page {page}: {e}")
        return []


def scrape_kompas_news(query: str, max_pages: int, delay: float = 1.0) -> List[str]:
    """
    Scrape news URLs from multiple pages of Kompas search results.

    Args:
        query: Search query string
        max_pages: Maximum number of pages to scrape
        delay: Delay between requests in seconds (default: 1.0)

    Returns:
        List of all collected news URLs
    """
    all_urls = []

    logger.info(f"Starting scrape for query: '{query}' with {max_pages} pages")

    for page in range(1, max_pages + 1):
        logger.info(f"Scraping page {page}/{max_pages}...")

        urls = get_news_urls_from_page(query, page)
        all_urls.extend(urls)

        # Add delay to be respectful to the server
        if page < max_pages:
            time.sleep(delay)

    # Remove duplicates while preserving order
    unique_urls = list(dict.fromkeys(all_urls))

    logger.info(f"Scraping complete! Total URLs collected: {len(unique_urls)}")
    return unique_urls


def save_urls_to_csv(urls: List[str], filename: str = 'kompas_news_urls.csv'):
    """
    Save collected URLs to a CSV file.

    Args:
        urls: List of URLs to save
        filename: Output CSV filename
    """
    try:
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['URL'])  # Header
            for url in urls:
                writer.writerow([url])

        logger.info(f"URLs saved to {filename}")
    except Exception as e:
        logger.error(f"Error saving to CSV: {e}")


def save_urls_to_txt(urls: List[str], filename: str = 'kompas_news_urls.txt'):
    """
    Save collected URLs to a text file.

    Args:
        urls: List of URLs to save
        filename: Output text filename
    """
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            for url in urls:
                f.write(url + '\n')

        logger.info(f"URLs saved to {filename}")
    except Exception as e:
        logger.error(f"Error saving to text file: {e}")


def main():
    # Configuration
    SEARCH_QUERY = "whoosh"
    MAX_PAGES = 149
    DELAY_BETWEEN_REQUESTS = 1.0  # seconds

    # Scrape news URLs
    urls = scrape_kompas_news(
        query=SEARCH_QUERY,
        max_pages=MAX_PAGES,
        delay=DELAY_BETWEEN_REQUESTS
    )

    # Save results
    if urls:
        save_urls_to_csv(urls, f'kompas_{SEARCH_QUERY}_urls.csv')
        save_urls_to_txt(urls, f'kompas_{SEARCH_QUERY}_urls.txt')

        # Print summary
        print(f"\n{'='*50}")
        print(f"Scraping Summary")
        print(f"{'='*50}")
        print(f"Search Query: {SEARCH_QUERY}")
        print(f"Pages Scraped: {MAX_PAGES}")
        print(f"Total URLs Collected: {len(urls)}")
        print(f"{'='*50}\n")

        # Print first 5 URLs as sample
        print("Sample URLs (first 5):")
        for i, url in enumerate(urls[:5], 1):
            print(f"{i}. {url}")
    else:
        logger.warning("No URLs were collected!")


if __name__ == "__main__":
    main()
