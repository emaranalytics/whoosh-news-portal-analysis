import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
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


class Liputan6NewsScraper:
    def __init__(self, headless: bool = False):
        """
        Initialize the Liputan6 news scraper with Selenium.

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

    def search_and_collect_urls(self, query: str, max_scrolls: int = 100, scroll_pause_time: float = 2.0) -> List[str]:
        """
        Scrape news URLs by using the search box and scrolling.

        Args:
            query: Search query string
            max_scrolls: Maximum number of scroll attempts (default: 100)
            scroll_pause_time: Time to wait between scrolls in seconds (default: 2.0)

        Returns:
            List of news article URLs
        """
        try:
            # Go to homepage first
            logger.info("Loading Liputan6 homepage...")
            self.driver.get("https://www.liputan6.com/")
            time.sleep(random.uniform(3, 5))

            # Find and click the search button/icon
            logger.info("Looking for search button...")
            search_selectors = [
                "button[class*='search']",
                "a[class*='search']",
                "div[class*='search']",
                "[data-toggle='search']",
                ".search-icon",
                "#search-button"
            ]

            search_button = None
            for selector in search_selectors:
                try:
                    search_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    logger.info(f"Found search button with selector: {selector}")
                    break
                except NoSuchElementException:
                    continue

            if search_button:
                try:
                    search_button.click()
                    logger.info("Clicked search button")
                    time.sleep(random.uniform(2, 3))
                except Exception as e:
                    logger.warning(f"Could not click search button: {e}")

            # Find search input field
            logger.info("Looking for search input field...")
            search_input = None
            input_selectors = [
                "input[type='search']",
                "input[name*='search']",
                "input[name='q']",
                "input[placeholder*='Cari']",
                "input[placeholder*='Search']",
                "#search-input",
                ".search-input"
            ]

            for selector in input_selectors:
                try:
                    search_input = self.driver.find_element(By.CSS_SELECTOR, selector)
                    logger.info(f"Found search input with selector: {selector}")
                    break
                except NoSuchElementException:
                    continue

            if not search_input:
                logger.error("Could not find search input field")
                # Try direct URL approach with different format
                logger.info("Trying alternative search URL format...")
                alt_urls = [
                    f"https://www.liputan6.com/search?q={query}",
                    f"https://www.liputan6.com/cari?q={query}",
                    f"https://www.liputan6.com/tag/{query}"
                ]

                for url in alt_urls:
                    logger.info(f"Trying URL: {url}")
                    self.driver.get(url)
                    time.sleep(5)

                    # Check if we're still on homepage or redirected
                    current_url = self.driver.current_url
                    logger.info(f"Current URL after navigation: {current_url}")

                    if current_url != "https://www.liputan6.com/" and "liputan6.com" in current_url:
                        logger.info("Successfully navigated to search page")
                        break
                else:
                    logger.error("All URL attempts failed")
                    return []
            else:
                # Type search query
                logger.info(f"Typing search query: {query}")
                search_input.clear()
                search_input.send_keys(query)
                time.sleep(random.uniform(1, 2))

                # Submit search
                logger.info("Submitting search...")
                search_input.send_keys(Keys.RETURN)
                time.sleep(random.uniform(5, 7))

            # Check current URL
            logger.info(f"Current URL: {self.driver.current_url}")
            logger.info(f"Page title: {self.driver.title}")

            # Now start scrolling and collecting URLs
            all_urls: Set[str] = set()
            last_height = self.driver.execute_script("return document.body.scrollHeight")
            scroll_count = 0
            no_new_content_count = 0
            max_no_new_content = 5

            logger.info("Starting to collect URLs...")

            # Try multiple link selectors
            link_selectors = [
                "article a[href*='liputan6.com']",
                "a[href*='/bisnis/']",
                "a[href*='/news/']",
                "a[href*='/tekno/']",
                "a[href*='/showbiz/']",
                "a[href*='/regional/']",
                "a[href*='/bola/']",
                "div[class*='article'] a[href*='liputan6.com']",
                "div[class*='list'] a[href*='liputan6.com']"
            ]

            while scroll_count < max_scrolls:
                scroll_count += 1
                urls_before = len(all_urls)

                # Try each selector to collect links
                for selector in link_selectors:
                    try:
                        links = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        for link in links:
                            try:
                                href = link.get_attribute('href')
                                if href and 'liputan6.com' in href and '/read/' in href:
                                    # Only collect article URLs (contain /read/)
                                    all_urls.add(href)
                            except:
                                continue
                    except:
                        continue

                urls_after = len(all_urls)
                new_urls_count = urls_after - urls_before

                logger.info(f"Scroll {scroll_count}/{max_scrolls}: Total URLs: {len(all_urls)} (+{new_urls_count} new)")

                if new_urls_count == 0:
                    no_new_content_count += 1
                else:
                    no_new_content_count = 0

                if no_new_content_count >= max_no_new_content:
                    logger.info(f"No new URLs after {max_no_new_content} scrolls. Stopping.")
                    break

                # Scroll down
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(scroll_pause_time + random.uniform(0, 1))

                # Check if page height changed
                new_height = self.driver.execute_script("return document.body.scrollHeight")
                if new_height == last_height:
                    # Try scroll trick
                    self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight - 500);")
                    time.sleep(0.5)
                    self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(scroll_pause_time)

                    newer_height = self.driver.execute_script("return document.body.scrollHeight")
                    if newer_height == last_height:
                        logger.info("Reached bottom of page")
                        break

                last_height = new_height
                time.sleep(random.uniform(0.5, 1.5))

            logger.info(f"Collection complete! Total unique URLs: {len(all_urls)}")
            return list(all_urls)

        except Exception as e:
            logger.error(f"Error during scraping: {e}")
            import traceback
            logger.debug(traceback.format_exc())
            return list(all_urls) if 'all_urls' in locals() else []

    def close(self):
        """Close the browser."""
        if self.driver:
            logger.info("Closing browser...")
            self.driver.quit()


def save_urls_to_csv(urls: List[str], filename: str = 'liputan6_news_urls.csv'):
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


def save_urls_to_txt(urls: List[str], filename: str = 'liputan6_news_urls.txt'):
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
        scraper = Liputan6NewsScraper(headless=HEADLESS)

        # Scrape news URLs with search and scroll
        urls = scraper.search_and_collect_urls(
            query=SEARCH_QUERY,
            max_scrolls=MAX_SCROLLS,
            scroll_pause_time=SCROLL_PAUSE_TIME
        )

        # Save results
        if urls:
            output_csv = f'liputan6_{SEARCH_QUERY}_urls.csv'
            output_txt = f'liputan6_{SEARCH_QUERY}_urls.txt'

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
