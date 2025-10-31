"""
URL Collector - Sequential version with long delays to avoid rate limits
Topic: Whoosh Kereta Cepat
Output: CSV files saved in a folder
"""

import pandas as pd
from GoogleNews import GoogleNews
import time
import os
from datetime import datetime, timedelta

def collect_urls_sequential(query, target_urls=4000, delay_between_pages=3):
    """
    Collect URLs sequentially with delays to avoid rate limits

    Args:
        query (str): Search query
        target_urls (int): Target number of URLs to collect
        delay_between_pages (int): Seconds to wait between page requests

    Returns:
        pd.DataFrame: DataFrame with collected URLs
    """
    print(f"\nStarting sequential collection...")
    print(f"Target: {target_urls} URLs")
    print(f"Delay between pages: {delay_between_pages} seconds")

    collected_data = []

    try:
        # Initialize GoogleNews - simple approach without date range
        print("\nInitializing GoogleNews...")
        googlenews = GoogleNews(lang='id', region='ID', period='6M')

        print(f"Searching for '{query}'...")
        googlenews.search(query)

        # Get results from first page
        print("Fetching page 1...")
        results = googlenews.results()
        print(f"Page 1: Found {len(results)} articles")

        for result in results:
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

        print(f"Collected {len(collected_data)} URLs so far")

        # Continue with more pages
        page = 2
        consecutive_errors = 0
        max_consecutive_errors = 3

        while len(collected_data) < target_urls and page <= 200:
            try:
                print(f"\nWaiting {delay_between_pages} seconds before next page...")
                time.sleep(delay_between_pages)

                print(f"Fetching page {page}...")
                googlenews.get_page(page)
                results = googlenews.results()

                if not results or len(results) == 0:
                    print(f"No more results on page {page}")
                    break

                print(f"Page {page}: Found {len(results)} articles")

                for result in results:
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

                print(f"Total collected: {len(collected_data)} URLs")
                consecutive_errors = 0  # Reset error counter on success
                page += 1

            except Exception as e:
                if '429' in str(e):
                    consecutive_errors += 1
                    wait_time = 30 * consecutive_errors  # Exponential backoff
                    print(f"Rate limit hit! Waiting {wait_time} seconds... (attempt {consecutive_errors}/{max_consecutive_errors})")
                    time.sleep(wait_time)

                    if consecutive_errors >= max_consecutive_errors:
                        print("Too many consecutive rate limit errors. Stopping.")
                        break
                else:
                    print(f"Error on page {page}: {e}")
                    consecutive_errors += 1
                    if consecutive_errors >= max_consecutive_errors:
                        break
                    time.sleep(5)

    except Exception as e:
        print(f"Error during collection: {e}")

    # Convert to DataFrame
    df = pd.DataFrame(collected_data)

    # Remove duplicates
    if len(df) > 0:
        print(f"\nRemoving duplicates...")
        original_count = len(df)
        df = df.drop_duplicates(subset=['link'], keep='first')
        print(f"Removed {original_count - len(df)} duplicates")

    return df

def save_to_folder(df, output_folder, base_name):
    """
    Save DataFrame to folder

    Args:
        df (pd.DataFrame): DataFrame to save
        output_folder (str): Folder to save files
        base_name (str): Base name for files
    """
    # Create output folder if it doesn't exist
    os.makedirs(output_folder, exist_ok=True)

    # Save complete file
    complete_file = os.path.join(output_folder, f"{base_name}_complete.csv")
    df.to_csv(complete_file, index=False, encoding='utf-8')
    print(f"\nSaved: {base_name}_complete.csv ({len(df)} rows)")

    # Save in chunks if more than 500 rows
    if len(df) > 500:
        rows_per_file = 500
        total_files = (len(df) // rows_per_file) + (1 if len(df) % rows_per_file > 0 else 0)

        print(f"Splitting into {total_files} files of {rows_per_file} rows each...")

        for i in range(total_files):
            start_idx = i * rows_per_file
            end_idx = min((i + 1) * rows_per_file, len(df))

            df_chunk = df.iloc[start_idx:end_idx]

            file_name = f"{base_name}_part_{i+1:03d}.csv"
            file_path = os.path.join(output_folder, file_name)

            df_chunk.to_csv(file_path, index=False, encoding='utf-8')
            print(f"  Saved: {file_name} ({len(df_chunk)} rows)")

if __name__ == "__main__":
    # Configuration
    search_query = "whoosh kereta cepat"
    target_urls = 4000
    delay_between_pages = 5  # 5 seconds between pages (conservative)
    output_folder = "whoosh_urls_data"
    base_name = "whoosh_urls"

    print("="*70)
    print("URL Collector - Sequential Version (Slow but Reliable)")
    print("Whoosh Kereta Cepat News Collection")
    print("="*70)
    print("\nThis will take a while due to rate limiting...")
    print(f"Estimated time: {(target_urls / 10 * delay_between_pages) / 60:.1f} minutes")
    print("="*70)

    start_time = time.time()

    # Collect URLs sequentially
    df = collect_urls_sequential(
        query=search_query,
        target_urls=target_urls,
        delay_between_pages=delay_between_pages
    )

    elapsed_time = time.time() - start_time

    print("\n" + "="*70)
    print(f"Collection completed in {elapsed_time:.2f} seconds ({elapsed_time/60:.1f} minutes)")
    print(f"Total URLs collected: {len(df)}")
    print("="*70)

    if len(df) > 0:
        # Save to files
        save_to_folder(df, output_folder, base_name)

        # Display summary
        print("\n" + "="*70)
        print("Summary Statistics")
        print("="*70)
        print(f"Total URLs: {len(df)}")
        print(f"Unique URLs: {df['link'].nunique()}")
        print(f"Output folder: {output_folder}/")

        if 'date' in df.columns and len(df['date'].dropna()) > 0:
            print(f"\nDate range: {df['date'].min()} to {df['date'].max()}")

        if 'media' in df.columns:
            print("\nTop 10 media sources:")
            print(df['media'].value_counts().head(10))

        print("\nFirst 5 rows:")
        print(df[['title', 'date', 'media']].head())

        print("\n" + "="*70)
        print(f"Files saved in folder: {output_folder}")
        print("="*70)
        print("\nNext steps:")
        print(f"1. Run clean_urls.py to clean the URLs")
        print("2. Review and validate cleaned URLs")
        print("3. Run scraper on validated URLs")
        print("="*70)
    else:
        print("\nNo URLs collected.")
        print("Google News may be blocking requests from your IP.")
        print("\nAlternatives:")
        print("1. Wait a few hours and try again")
        print("2. Try from a different network/IP")
        print("3. Use a VPN")
        print("4. Manually collect URLs from news sites")
