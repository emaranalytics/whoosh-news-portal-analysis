from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import time
import csv
import logging
from typing import List
import random

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class KompasNewsScraperPlaywright:
    def __init__(self, headless: bool = False):
        """
        Initialize the Kompas news scraper with Playwright.

        Args:
            headless: Run browser in headless mode (default: False)
        """
        self.headless = headless
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

    def setup_browser(self):
        """Setup Playwright browser."""
        logger.info("Initializing Playwright browser...")

        self.playwright = sync_playwright().start()

        # Launch browser with various options to avoid detection
        self.browser = self.playwright.chromium.launch(
            headless=self.headless,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--no-sandbox',
                '--disable-dev-shm-usage'
            ]
        )

        # Create context with realistic settings
        self.context = self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )

        # Add extra headers
        self.context.set_extra_http_headers({
            'Accept-Language': 'en-US,en;q=0.9,id;q=0.8',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        })

        self.page = self.context.new_page()

        logger.info("Playwright browser initialized successfully")

    def get_news_urls_from_page(self, query: str, page_num: int) -> List[str]:
        """
        Scrape news URLs from a single page.

        Args:
            query: Search query string
            page_num: Page number to scrape

        Returns:
            List of news article URLs
        """
        url = f"https://search.kompas.com/search?q={query}&page={page_num}"

        try:
            logger.info(f"Loading page {page_num}: {url}")

            # Navigate to the page
            self.page.goto(url, wait_until='networkidle', timeout=30000)

            # Random delay to simulate human behavior
            time.sleep(random.uniform(2, 4))

            # Wait for article links to load
            try:
                self.page.wait_for_selector('.article-link', timeout=15000)
            except PlaywrightTimeoutError:
                logger.warning(f"Timeout waiting for articles on page {page_num}")
                return []

            # Scroll to load all content
            self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            time.sleep(random.uniform(1, 2))

            # Get all article links
            article_elements = self.page.query_selector_all('.article-link')

            urls = []
            for element in article_elements:
                try:
                    href = element.get_attribute('href')
                    if href and href.startswith('http'):
                        urls.append(href)
                except Exception as e:
                    logger.debug(f"Error extracting URL: {e}")
                    continue

            logger.info(f"Page {page_num}: Found {len(urls)} URLs")
            return urls

        except Exception as e:
            logger.error(f"Error scraping page {page_num}: {e}")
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
        # Setup browser before scraping
        self.setup_browser()

        all_urls = []
        consecutive_empty_pages = 0
        max_consecutive_empty = 3  # Stop if 3 consecutive pages are empty

        logger.info(f"Starting scrape for query: '{query}' from page {start_page} to {max_pages}")

        for page_num in range(start_page, max_pages + 1):
            logger.info(f"Scraping page {page_num}/{max_pages}...")

            urls = self.get_news_urls_from_page(query, page_num)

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
        """Close the browser and playwright."""
        if self.page:
            self.page.close()
        if self.context:
            self.context.close()
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        logger.info("Browser closed")


def save_urls_to_csv(urls: List[str], filename: str = 'kompas_news_urls.csv'):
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


def save_urls_to_txt(urls: List[str], filename: str = 'kompas_news_urls.txt'):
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
    MAX_PAGES = 149
    HEADLESS = False  # Set to True to run without GUI

    scraper = None

    try:
        # Initialize scraper
        scraper = KompasNewsScraperPlaywright(headless=HEADLESS)

        # Scrape news URLs
        urls = scraper.scrape_all_pages(
            query=SEARCH_QUERY,
            max_pages=MAX_PAGES,
            start_page=START_PAGE
        )

        # Save results
        if urls:
            output_csv = f'kompas_{SEARCH_QUERY}_urls.csv'
            output_txt = f'kompas_{SEARCH_QUERY}_urls.txt'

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
