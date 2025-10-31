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
    url = "https://www.tempo.co/search?q=whoosh&page=1"
    print(f"Navigating to: {url}")
    driver.get(url)

    print("Waiting 10 seconds for page to load...")
    time.sleep(10)

    print(f"Current URL: {driver.current_url}")
    print(f"Page title: {driver.title}")

    # Try to find elements
    print("\nSearching for elements...")

    # Try different selectors
    selectors = [
        ("figure", By.TAG_NAME),
        ("article", By.TAG_NAME),
        ("a[href*='tempo.co']", By.CSS_SELECTOR),
        ("a[href*='/ekonomi/']", By.CSS_SELECTOR),
        ("div[class*='container']", By.CSS_SELECTOR),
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

    tempo_links = []
    print("\nFirst 30 tempo.co links found:")
    for link in all_links:
        try:
            href = link.get_attribute('href')
            if href and 'tempo.co' in href:
                text = link.text.strip()[:60]
                print(f"  Text: '{text}' -> {href}")
                tempo_links.append(href)
                if len(tempo_links) >= 30:
                    break
        except:
            continue

    print(f"\nTotal tempo.co links found: {len([l for l in all_links if 'tempo.co' in str(l.get_attribute('href'))])}")

    # Save screenshot
    print("\nSaving screenshot...")
    driver.save_screenshot("tempo_debug.png")
    print("Screenshot saved as tempo_debug.png")

    # Save page source
    print("Saving page source...")
    with open("tempo_page_source.html", "w", encoding="utf-8") as f:
        f.write(driver.page_source)
    print("Page source saved as tempo_page_source.html")

    print("\nPress Enter to close browser...")
    input()

finally:
    print("Closing browser...")
    driver.quit()
    print("Done!")
