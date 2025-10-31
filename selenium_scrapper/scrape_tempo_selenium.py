import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import csv
import logging
from typing import List
import random
import re

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TempoNewsScraper:
    def __init__(self, headless: bool = False):
        """
        Initialize the Tempo.co news scraper with Selenium.

        Args:
            headless: Run browser in headless mode (default: False)
        """
        self.headless = headless
        self.driver = None
        self.setup_driver()

    def setup_driver(self):
        """Setup undetected Chrome driver."""
        options = uc.ChromeOptions()

        if self.headless:
            options.add_argument('--headless=new')

        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_argument('--disable-notifications')
        options.add_argument('--disable-popup-blocking')

        # Random window size to appear more human-like
        window_sizes = ['1920,1080', '1366,768', '1440,900', '1536,864']
        options.add_argument(f'--window-size={random.choice(window_sizes)}')

        logger.info("Initializing Chrome driver...")
        self.driver = uc.Chrome(options=options)
        self.driver.implicitly_wait(10)
        logger.info("Chrome driver initialized successfully")

    def get_news_urls_from_page(self, query: str, page: int) -> List[str]:
        """
        Scrape news URLs from a single page.

        Args:
            query: Search query string
            page: Page number to scrape

        Returns:
            List of news article URLs
        """
        url = f"https://www.tempo.co/search?q={query}&page={page}"

        try:
            logger.info(f"Loading page {page}: {url}")
            self.driver.get(url)

            # Random delay to simulate human behavior
            time.sleep(random.uniform(2, 4))

            # Wait for content to load
            try:
                # Based on screenshot: figure element with class containing flex
                WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.TAG_NAME, "figure"))
                )
            except TimeoutException:
                logger.warning(f"Timeout waiting for content on page {page}")
                return []

            # Scroll to load all content
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(random.uniform(1, 2))

            # Find all links to tempo.co articles
            urls = []

            # Find all links (both absolute and relative)
            all_links = self.driver.find_elements(By.TAG_NAME, "a")

            for link in all_links:
                try:
                    href = link.get_attribute('href')

                    # Skip empty hrefs
                    if not href:
                        continue

                    # Convert relative URLs to absolute URLs
                    if href.startswith('/'):
                        href = 'https://www.tempo.co' + href

                    # Only process tempo.co URLs
                    if 'tempo.co' not in href:
                        continue

                    # Parse the URL to check if it's an article
                    # Article URLs have format: https://www.tempo.co/{category}/{slug}-{id}
                    # Examples:
                    # - https://www.tempo.co/politik/prabowo-akan-rapat-khusus-bahas-utang-kereta-cepat-whoosh-2084656
                    # - https://www.tempo.co/ekonomi/whoosh-tawarkan-sejumlah-promo-2067224

                    # Exclude non-article URLs
                    excluded_patterns = [
                        'tempo.co/search',
                        'tempo.co/tag/',
                        'tempo.co/harian',
                        'tempo.co/mingguan',
                        'tempo.co/plus',
                        'tempo.co/indeks',
                        'tempo.co/author',
                        'subscribe.tempo.co',
                        'tempo.co/?',
                        'tempo.co/#'
                    ]

                    # Skip if matches excluded patterns
                    if any(pattern in href for pattern in excluded_patterns):
                        continue

                    # Check if it's a valid article URL
                    # Articles typically end with a number (article ID)
                    # Format: /category/slug-articleid or /category/very-long-slug-articleid
                    # The article ID is at the end after the last hyphen
                    if re.search(r'/[a-z-]+/.+-\d+$', href):
                        urls.append(href)
                    # Also check for URLs that have the pattern but might have trailing slash
                    elif re.search(r'/[a-z-]+/.+-\d+/', href) and href.count('/') <= 5:
                        # Remove trailing slash if present
                        clean_href = href.rstrip('/')
                        urls.append(clean_href)

                except Exception as e:
                    logger.debug(f"Error extracting href: {e}")
                    continue

            # Remove duplicates while preserving order
            unique_urls = list(dict.fromkeys(urls))

            logger.info(f"Page {page}: Found {len(unique_urls)} URLs")
            return unique_urls

        except Exception as e:
            logger.error(f"Error scraping page {page}: {e}")
            import traceback
            logger.debug(traceback.format_exc())
            return []

    def scrape_all_pages(self, query: str, max_pages: int, start_page: int = 1) -> List[str]:
        """
        Scrape news URLs from multiple pages.

        Args:
            query: Search query string
            max_pages: Maximum number of pages to scrape
            start_page: Starting page number (default: 1)

        Returns:
            List of all collected news URLs
        """
        all_urls = []
        consecutive_empty_pages = 0
        max_consecutive_empty = 3  # Stop if 3 consecutive pages are empty

        logger.info(f"Starting scrape for query: '{query}' from page {start_page} to {max_pages}")

        for page in range(start_page, max_pages + 1):
            logger.info(f"Scraping page {page}/{max_pages}...")

            urls = self.get_news_urls_from_page(query, page)

            if urls:
                all_urls.extend(urls)
                consecutive_empty_pages = 0
            else:
                consecutive_empty_pages += 1
                logger.warning(f"Empty page detected: {consecutive_empty_pages} consecutive empty pages")

                if consecutive_empty_pages >= max_consecutive_empty:
                    logger.warning(f"Stopping: {max_consecutive_empty} consecutive empty pages detected")
                    break

            # Random delay between pages
            delay = random.uniform(2, 5)
            logger.debug(f"Waiting {delay:.2f} seconds before next page...")
            time.sleep(delay)

        # Remove duplicates while preserving order
        unique_urls = list(dict.fromkeys(all_urls))

        logger.info(f"Scraping complete! Total unique URLs collected: {len(unique_urls)}")
        return unique_urls

    def close(self):
        """Close the browser."""
        if self.driver:
            logger.info("Closing browser...")
            self.driver.quit()


def save_urls_to_csv(urls: List[str], filename: str = 'tempo_news_urls.csv'):
    """Save collected URLs to a CSV file."""
    try:
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Index', 'URL'])
            for idx, url in enumerate(urls, 1):
                writer.writerow([idx, url])

        logger.info(f"URLs saved to {filename}")
    except Exception as e:
        logger.error(f"Error saving to CSV: {e}")


def save_urls_to_txt(urls: List[str], filename: str = 'tempo_news_urls.txt'):
    """Save collected URLs to a text file."""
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
    START_PAGE = 1
    MAX_PAGES = 38
    HEADLESS = False  # Set to True to run without GUI

    scraper = None

    try:
        # Initialize scraper
        scraper = TempoNewsScraper(headless=HEADLESS)

        # Scrape news URLs
        urls = scraper.scrape_all_pages(
            query=SEARCH_QUERY,
            max_pages=MAX_PAGES,
            start_page=START_PAGE
        )

        # Save results
        if urls:
            output_csv = f'tempo_{SEARCH_QUERY}_urls.csv'
            output_txt = f'tempo_{SEARCH_QUERY}_urls.txt'

            save_urls_to_csv(urls, output_csv)
            save_urls_to_txt(urls, output_txt)

            # Print summary
            print(f"\n{'='*60}")
            print(f"Scraping Summary")
            print(f"{'='*60}")
            print(f"Search Query: {SEARCH_QUERY}")
            print(f"Total URLs Collected: {len(urls)}")
            print(f"Output Files:")
            print(f"  - {output_csv}")
            print(f"  - {output_txt}")
            print(f"{'='*60}\n")

            # Print first 10 URLs as sample
            print("Sample URLs (first 10):")
            for i, url in enumerate(urls[:10], 1):
                print(f"{i}. {url}")
        else:
            logger.warning("No URLs were collected!")

    except KeyboardInterrupt:
        logger.info("\nScraping interrupted by user")

    except Exception as e:
        logger.error(f"An error occurred: {e}")
        import traceback
        traceback.print_exc()

    finally:
        # Always close the browser
        if scraper:
            scraper.close()


if __name__ == "__main__":
    main()
