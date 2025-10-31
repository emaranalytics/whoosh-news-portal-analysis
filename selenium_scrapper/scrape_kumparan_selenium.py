import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import csv
import logging
from typing import List, Set
import random

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class KumparanNewsScraper:
    def __init__(self, headless: bool = False):
        """
        Initialize the Kumparan news scraper with Selenium.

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

    def scroll_and_collect_urls(self, query: str, max_scrolls: int = 100, scroll_pause_time: float = 2.0) -> List[str]:
        """
        Scrape news URLs by scrolling to the bottom of the page.

        Args:
            query: Search query string
            max_scrolls: Maximum number of scroll attempts (default: 100)
            scroll_pause_time: Time to wait between scrolls in seconds (default: 2.0)

        Returns:
            List of news article URLs
        """
        url = f"https://kumparan.com/search/{query}"

        try:
            logger.info(f"Loading page: {url}")
            self.driver.get(url)

            # Wait for initial content to load
            time.sleep(random.uniform(5, 7))

            # Wait for article links to load
            try:
                WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "a[aria-label='news-card-label-link']"))
                )
            except TimeoutException:
                logger.warning("Timeout waiting for articles to load")
                return []

            all_urls: Set[str] = set()  # Use set to avoid duplicates during collection
            last_height = self.driver.execute_script("return document.body.scrollHeight")
            scroll_count = 0
            no_new_content_count = 0
            max_no_new_content = 5  # Stop if no new content after 5 scrolls

            logger.info("Starting infinite scroll...")

            while scroll_count < max_scrolls:
                scroll_count += 1

                # Get current URLs before scroll
                urls_before = len(all_urls)

                # Collect URLs from current view
                # Based on the provided HTML: a[aria-label='news-card-label-link']
                article_links = self.driver.find_elements(
                    By.CSS_SELECTOR,
                    "a[aria-label='news-card-label-link']"
                )

                for link in article_links:
                    try:
                        href = link.get_attribute('href')

                        # Convert relative URLs to absolute URLs
                        if href:
                            if href.startswith('/'):
                                href = 'https://kumparan.com' + href

                            # Only collect kumparan.com article URLs
                            if 'kumparan.com' in href and not any(excluded in href for excluded in [
                                '/search/', '/tag/', '/channel/', '/user/', '/signup', '/login'
                            ]):
                                all_urls.add(href)
                    except Exception as e:
                        logger.debug(f"Error extracting URL: {e}")
                        continue

                urls_after = len(all_urls)
                new_urls_count = urls_after - urls_before

                logger.info(f"Scroll {scroll_count}/{max_scrolls}: Total URLs collected: {len(all_urls)} (+{new_urls_count} new)")

                # Check if new content was loaded
                if new_urls_count == 0:
                    no_new_content_count += 1
                    logger.debug(f"No new content: {no_new_content_count}/{max_no_new_content}")
                else:
                    no_new_content_count = 0  # Reset counter if new content found

                # Stop if no new content for several consecutive scrolls
                if no_new_content_count >= max_no_new_content:
                    logger.info(f"No new content after {max_no_new_content} consecutive scrolls. Stopping.")
                    break

                # Scroll down to bottom
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

                # Wait for content to load
                time.sleep(scroll_pause_time + random.uniform(0, 1))

                # Calculate new scroll height and compare with last scroll height
                new_height = self.driver.execute_script("return document.body.scrollHeight")

                if new_height == last_height:
                    # Try scrolling up a bit and then down again (sometimes triggers lazy load)
                    self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight - 500);")
                    time.sleep(0.5)
                    self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(scroll_pause_time)

                    # Check again
                    newer_height = self.driver.execute_script("return document.body.scrollHeight")
                    if newer_height == last_height:
                        logger.info("Reached bottom of page (no more content to load)")
                        # Do one final collection
                        article_links = self.driver.find_elements(
                            By.CSS_SELECTOR,
                            "a[aria-label='news-card-label-link']"
                        )
                        for link in article_links:
                            try:
                                href = link.get_attribute('href')
                                if href:
                                    if href.startswith('/'):
                                        href = 'https://kumparan.com' + href
                                    if 'kumparan.com' in href and not any(excluded in href for excluded in [
                                        '/search/', '/tag/', '/channel/', '/user/', '/signup', '/login'
                                    ]):
                                        all_urls.add(href)
                            except Exception:
                                continue
                        break

                last_height = new_height

                # Random delay to simulate human behavior
                time.sleep(random.uniform(0.5, 1.5))

            logger.info(f"Scrolling complete! Total unique URLs collected: {len(all_urls)}")
            return list(all_urls)

        except Exception as e:
            logger.error(f"Error during scrolling and scraping: {e}")
            import traceback
            logger.debug(traceback.format_exc())
            return list(all_urls) if 'all_urls' in locals() else []

    def close(self):
        """Close the browser."""
        if self.driver:
            logger.info("Closing browser...")
            self.driver.quit()


def save_urls_to_csv(urls: List[str], filename: str = 'kumparan_news_urls.csv'):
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


def save_urls_to_txt(urls: List[str], filename: str = 'kumparan_news_urls.txt'):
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
    MAX_SCROLLS = 100  # Maximum number of scroll attempts
    SCROLL_PAUSE_TIME = 2.0  # Seconds to wait between scrolls
    HEADLESS = False  # Set to True to run without GUI

    scraper = None

    try:
        # Initialize scraper
        scraper = KumparanNewsScraper(headless=HEADLESS)

        # Scrape news URLs with infinite scroll
        urls = scraper.scroll_and_collect_urls(
            query=SEARCH_QUERY,
            max_scrolls=MAX_SCROLLS,
            scroll_pause_time=SCROLL_PAUSE_TIME
        )

        # Save results
        if urls:
            output_csv = f'kumparan_{SEARCH_QUERY}_urls.csv'
            output_txt = f'kumparan_{SEARCH_QUERY}_urls.txt'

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
