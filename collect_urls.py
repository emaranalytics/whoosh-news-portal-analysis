"""
URL Collector - Get news URLs from Google News
Topic: Whoosh Kereta Cepat
Output: CSV with URLs and metadata for validation
"""

import pandas as pd
from GoogleNews import GoogleNews
import time

def collect_news_urls(query, num_results=100):
    """
    Collect news URLs from Google News

    Args:
        query (str): Search query
        num_results (int): Number of URLs to collect

    Returns:
        pd.DataFrame: DataFrame with URLs and metadata
    """
    print(f"Collecting URLs for '{query}'...")
    collected_data = []

    try:
        # Initialize GoogleNews with Indonesian settings
        googlenews = GoogleNews(lang='id', region='ID', period='1y')

        # Search for the query
        print("Searching Google News...")
        googlenews.search(query)

        # Get results from first page
        results = googlenews.results()
        print(f"Found {len(results)} articles on page 1")

        # Collect data from first page
        for result in results:
            if len(collected_data) >= num_results:
                break

            data = {
                'title': result.get('title', ''),
                'date': result.get('date', ''),
                'desc': result.get('desc', ''),
                'link': result.get('link', ''),
                'media': result.get('media', ''),
                'img': result.get('img', ''),
                'page': 1
            }
            collected_data.append(data)
            print(f"[{len(collected_data)}/{num_results}] {data['title'][:60]}...")

        # Get more pages if needed
        page = 2
        while len(collected_data) < num_results and page <= 10:
            try:
                print(f"\nFetching page {page}...")
                googlenews.get_page(page)
                results = googlenews.results()

                if not results or len(results) == 0:
                    print("No more results available")
                    break

                print(f"Found {len(results)} articles on page {page}")

                for result in results:
                    if len(collected_data) >= num_results:
                        break

                    data = {
                        'title': result.get('title', ''),
                        'date': result.get('date', ''),
                        'desc': result.get('desc', ''),
                        'link': result.get('link', ''),
                        'media': result.get('media', ''),
                        'img': result.get('img', ''),
                        'page': page
                    }
                    collected_data.append(data)
                    print(f"[{len(collected_data)}/{num_results}] {data['title'][:60]}...")

                page += 1
                time.sleep(1)

            except Exception as e:
                print(f"Error getting page {page}: {e}")
                break

    except Exception as e:
        print(f"Error during collection: {e}")

    # Convert to DataFrame
    df = pd.DataFrame(collected_data)

    return df

if __name__ == "__main__":
    # Configuration
    search_query = "whoosh kereta cepat"
    num_urls = 100
    output_file = "whoosh_urls.csv"

    print("="*60)
    print("URL Collector - Whoosh Kereta Cepat")
    print("="*60)

    # Collect URLs
    df = collect_news_urls(search_query, num_urls)

    # Save to CSV
    df.to_csv(output_file, index=False, encoding='utf-8')

    print("\n" + "="*60)
    print(f"Successfully saved {len(df)} URLs to {output_file}")
    print("="*60)

    # Display summary
    print("\nSummary:")
    print(f"Total URLs collected: {len(df)}")
    print(f"Unique URLs: {df['link'].nunique()}")
    print(f"Date range: {df['date'].min()} to {df['date'].max()}")

    if len(df) > 0:
        print("\nTop 5 media sources:")
        print(df['media'].value_counts().head())

        print("\nFirst 5 rows:")
        print(df[['title', 'date', 'media', 'link']].head())

    print("\n" + "="*60)
    print("Next steps:")
    print("1. Open and validate the URLs in whoosh_urls.csv")
    print("2. Remove any invalid/irrelevant URLs")
    print("3. Save the cleaned file")
    print("4. Run the scraper on validated URLs")
    print("="*60)
