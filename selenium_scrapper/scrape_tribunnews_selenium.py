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
import urllib.parse

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TribunNewsScraper:
    def __init__(self, headless: bool = False):
        """
        Initialize the TribunNews scraper with Selenium.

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
        # TribunNews uses Google Custom Search
        # URL format with page number in the fragment
        base_url = "https://www.tribunnews.com/search"
        params = {
            'q': query,
            'cx': 'partner-pub-f6e618dd8369c4970',
            'cof': 'FORID:10',
            'ie': 'UTF-8',
            'siteurl': 'tribunnews.com'
        }

        # Construct URL with query parameters and fragment for page navigation
        query_string = urllib.parse.urlencode(params)
        url = f"{base_url}?{query_string}#gsc.tab=0&gsc.q={urllib.parse.quote(query)}&gsc.page={page}"

        try:
            logger.info(f"Loading page {page}: {url}")
            self.driver.get(url)

            # Wait longer for Google Custom Search to load
            time.sleep(random.uniform(3, 5))

            # Wait for the search results to load
            try:
                # Wait for the gsc-webResult container
                WebDriverWait(self.driver, 20).until(
                    EC.presence_of_element_located((By.CLASS_NAME, "gsc-webResult"))
                )
                # Additional wait for results to fully render
                time.sleep(random.uniform(2, 3))
            except TimeoutException:
                logger.warning(f"Timeout waiting for search results on page {page}")
                return []

            # Scroll to load all content
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(random.uniform(1, 2))

            # Find all search result items
            # Based on the screenshot: div.gsc-webResult > div.gsc-result > a.gs-title
            result_elements = self.driver.find_elements(By.CSS_SELECTOR, "div.gsc-webResult a.gs-title")

            urls = []
            for element in result_elements:
                try:
                    href = element.get_attribute('href')

                    # Skip Google redirect URLs and only keep tribunnews.com URLs
                    if href and 'tribunnews.com' in href and not href.startswith('https://www.google.com/url'):
                        urls.append(href)
                    elif href and href.startswith('https://www.google.com/url'):
                        # Extract the actual URL from Google redirect
                        if '&url=' in href:
                            actual_url = href.split('&url=')[1].split('&')[0]
                            actual_url = urllib.parse.unquote(actual_url)
                            if 'tribunnews.com' in actual_url:
                                urls.append(actual_url)
                except Exception as e:
                    logger.debug(f"Error extracting URL: {e}")
                    continue

            logger.info(f"Page {page}: Found {len(urls)} URLs")
            return urls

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

            # Random delay between pages (longer for Google Custom Search)
            delay = random.uniform(3, 6)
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


def save_urls_to_csv(urls: List[str], filename: str = 'tribunnews_urls.csv'):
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


def save_urls_to_txt(urls: List[str], filename: str = 'tribunnews_urls.txt'):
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
    MAX_PAGES = 10
    HEADLESS = False  # Set to True to run without GUI

    scraper = None

    try:
        # Initialize scraper
        scraper = TribunNewsScraper(headless=HEADLESS)

        # Scrape news URLs
        urls = scraper.scrape_all_pages(
            query=SEARCH_QUERY,
            max_pages=MAX_PAGES,
            start_page=START_PAGE
        )

        # Save results
        if urls:
            output_csv = f'tribunnews_{SEARCH_QUERY}_urls.csv'
            output_txt = f'tribunnews_{SEARCH_QUERY}_urls.txt'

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
