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


class CNNIndonesiaNewsScraper:
    def __init__(self, headless: bool = False):
        """
        Initialize the CNN Indonesia news scraper with Selenium.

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
        url = f"https://www.cnnindonesia.com/search?query={query}&page={page}"

        try:
            logger.info(f"Loading page {page}: {url}")
            self.driver.get(url)

            # Random delay to simulate human behavior
            time.sleep(random.uniform(2, 4))

            # Wait for article list to load
            try:
                # Based on screenshot: article.flex-grow
                WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "article.flex-grow"))
                )
            except TimeoutException:
                logger.warning(f"Timeout waiting for articles on page {page}")
                return []

            # Scroll to load all content
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(random.uniform(1, 2))

            # Find all article elements
            # Based on screenshot: article.flex-grow contains links
            article_elements = self.driver.find_elements(By.CSS_SELECTOR, "article.flex-grow")

            urls = []
            for article in article_elements:
                try:
                    # Find all links within the article
                    all_links = article.find_elements(By.TAG_NAME, "a")

                    for link in all_links:
                        try:
                            href = link.get_attribute('href')
                            if href and href.startswith('http') and 'cnnindonesia.com' in href:
                                # Filter out non-article URLs (must contain year pattern like /2023/, /2024/, /2025/)
                                # Article URLs typically look like: https://www.cnnindonesia.com/ekonomi/20230924160208-92-1003092/...
                                if any(section in href for section in ['/ekonomi/', '/internasional/', '/nasional/',
                                                                        '/olahraga/', '/hiburan/', '/teknologi/',
                                                                        '/gaya-hidup/', '/sport/']):
                                    # Only add if it contains a date pattern (articles have dates in URL)
                                    if re.search(r'/\d{14}-\d+-\d+/', href):
                                        urls.append(href)
                                        break  # Found the main article link, move to next article
                        except Exception as e:
                            logger.debug(f"Error extracting href: {e}")
                            continue

                except Exception as e:
                    logger.debug(f"Error extracting URL from article: {e}")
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


def save_urls_to_csv(urls: List[str], filename: str = 'cnnindonesia_news_urls.csv'):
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


def save_urls_to_txt(urls: List[str], filename: str = 'cnnindonesia_news_urls.txt'):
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
    MAX_PAGES = 33
    HEADLESS = False  # Set to True to run without GUI

    scraper = None

    try:
        # Initialize scraper
        scraper = CNNIndonesiaNewsScraper(headless=HEADLESS)

        # Scrape news URLs
        urls = scraper.scrape_all_pages(
            query=SEARCH_QUERY,
            max_pages=MAX_PAGES,
            start_page=START_PAGE
        )

        # Save results
        if urls:
            output_csv = f'cnnindonesia_{SEARCH_QUERY}_urls.csv'
            output_txt = f'cnnindonesia_{SEARCH_QUERY}_urls.txt'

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
