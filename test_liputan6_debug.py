import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
import time

# Simple test script to debug the issue
print("Initializing Chrome driver...")
options = uc.ChromeOptions()
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')
options.add_argument('--window-size=1920,1080')

driver = uc.Chrome(options=options)

try:
    url = "https://www.liputan6.com/search?q=whoosh"
    print(f"Navigating to: {url}")
    driver.get(url)

    print("Waiting 10 seconds for page to load...")
    time.sleep(10)

    print(f"Current URL: {driver.current_url}")
    print(f"Page title: {driver.title}")

    # Try to find any articles
    print("\nSearching for articles...")

    # Try different selectors
    selectors = [
        ("article", By.TAG_NAME),
        ("a[href*='liputan6.com']", By.CSS_SELECTOR),
        ("div[class*='search']", By.CSS_SELECTOR),
    ]

    for selector, by_type in selectors:
        try:
            elements = driver.find_elements(by_type, selector)
            print(f"  Found {len(elements)} elements with selector: {selector}")
        except Exception as e:
            print(f"  Error with selector {selector}: {e}")

    # Get all links
    all_links = driver.find_elements(By.TAG_NAME, "a")
    print(f"\nTotal links on page: {len(all_links)}")

    liputan6_links = []
    for link in all_links[:50]:  # Check first 50 links
        try:
            href = link.get_attribute('href')
            if href and 'liputan6.com' in href:
                text = link.text.strip()
                if text:
                    print(f"  Link: {text[:50]}... -> {href[:80]}")
                    liputan6_links.append(href)
        except:
            continue

    print(f"\nFound {len(liputan6_links)} liputan6.com links")

    # Save screenshot
    print("\nSaving screenshot...")
    driver.save_screenshot("liputan6_debug.png")
    print("Screenshot saved as liputan6_debug.png")

    # Save page source
    print("Saving page source...")
    with open("liputan6_page_source.html", "w", encoding="utf-8") as f:
        f.write(driver.page_source)
    print("Page source saved as liputan6_page_source.html")

    print("\nPress Enter to close browser...")
    input()

finally:
    print("Closing browser...")
    driver.quit()
    print("Done!")
