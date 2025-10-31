"""
Test script to verify the parallel scraper with a small sample
"""

import pandas as pd
from news_scrapper_parallel import scrape_urls_parallel
import time

# Read the CSV and get first 10 URLs for testing
df_urls = pd.read_csv('news_portal/all_news_4000_random.csv')
test_urls = df_urls['URL'].head(10).tolist()

print(f"Testing with {len(test_urls)} URLs...")
print("\nTest URLs:")
for i, url in enumerate(test_urls, 1):
    print(f"{i}. {url}")

# Start scraping
start_time = time.time()
df_results = scrape_urls_parallel(
    urls=test_urls,
    max_workers=5,
    output_dir='news_portal/test'
)

elapsed_time = time.time() - start_time

# Show results
print("\n" + "="*60)
print("TEST RESULTS")
print("="*60)
print(f"Total processed: {len(df_results)}")
print(f"Successful: {len(df_results[df_results['status'] == 'success'])}")
print(f"Failed: {len(df_results[df_results['status'] == 'failed'])}")
print(f"Time: {elapsed_time:.2f} seconds")

# Save test results
df_results.to_csv('news_portal/test/test_results.csv', index=False, encoding='utf-8')
print(f"\nTest results saved to: news_portal/test/test_results.csv")

# Show sample
print("\n" + "="*60)
print("SAMPLE RESULTS:")
print("="*60)
for idx, row in df_results.iterrows():
    print(f"\n{idx+1}. Status: {row['status']}")
    print(f"   URL: {row['url']}")
    if row['status'] == 'success':
        print(f"   Title: {row['title'][:80]}...")
        print(f"   Text length: {len(row['text'])} chars")
    else:
        print(f"   Error: {row['error']}")
