"""
URL Collector - Parallel version for collecting large number of URLs
Topic: Whoosh Kereta Cepat
Output: Multiple CSVs saved in a folder
"""

import pandas as pd
from GoogleNews import GoogleNews
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import os
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta

def collect_urls_for_date_range(query, start_date, end_date, max_pages, batch_id, initial_delay=0):
    """
    Collect URLs for a specific date range

    Args:
        query (str): Search query
        start_date (str): Start date in MM/DD/YYYY format
        end_date (str): End date in MM/DD/YYYY format
        max_pages (int): Maximum pages to fetch
        batch_id (int): Batch identifier
        initial_delay (int): Initial delay before starting (seconds)

    Returns:
        list: List of collected data
    """
    # Stagger the start times to avoid rate limits
    if initial_delay > 0:
        print(f"[Batch {batch_id}] Waiting {initial_delay} seconds before starting...")
        time.sleep(initial_delay)

    print(f"[Batch {batch_id}] Starting collection for {start_date} to {end_date}")
    collected_data = []

    try:
        # Initialize GoogleNews with date range
        googlenews = GoogleNews(lang='id', region='ID')
        googlenews.set_time_range(start_date, end_date)

        time.sleep(1)  # Small delay before search
        googlenews.search(query)

        for page in range(1, max_pages + 1):
            try:
                if page == 1:
                    # First page is already loaded
                    results = googlenews.results()
                else:
                    time.sleep(2)  # Longer delay to avoid rate limits
                    googlenews.get_page(page)
                    results = googlenews.results()

                if not results:
                    print(f"[Batch {batch_id}] No results on page {page}")
                    break

                print(f"[Batch {batch_id}] Page {page}: Found {len(results)} articles")

                for result in results:
                    data = {
                        'title': result.get('title', ''),
                        'date': result.get('date', ''),
                        'desc': result.get('desc', ''),
                        'link': result.get('link', ''),
                        'media': result.get('media', ''),
                        'img': result.get('img', ''),
                        'page': page,
                        'batch': batch_id,
                        'date_range': f"{start_date} to {end_date}"
                    }
                    collected_data.append(data)

                time.sleep(1)  # Delay between pages

            except Exception as e:
                if '429' in str(e):
                    print(f"[Batch {batch_id}] Rate limit hit on page {page}, waiting 15 seconds...")
                    time.sleep(15)
                    # Try one more time after waiting
                    try:
                        time.sleep(2)
                        googlenews.get_page(page)
                        results = googlenews.results()
                        if results:
                            print(f"[Batch {batch_id}] Retry successful for page {page}")
                            for result in results:
                                data = {
                                    'title': result.get('title', ''),
                                    'date': result.get('date', ''),
                                    'desc': result.get('desc', ''),
                                    'link': result.get('link', ''),
                                    'media': result.get('media', ''),
                                    'img': result.get('img', ''),
                                    'page': page,
                                    'batch': batch_id,
                                    'date_range': f"{start_date} to {end_date}"
                                }
                                collected_data.append(data)
                    except:
                        print(f"[Batch {batch_id}] Retry failed, continuing to next page...")
                else:
                    print(f"[Batch {batch_id}] Error on page {page}: {e}")
                    break

    except Exception as e:
        print(f"[Batch {batch_id}] Error: {e}")

    print(f"[Batch {batch_id}] Completed. Collected {len(collected_data)} URLs")
    return collected_data

def generate_date_ranges(months_back=6):
    """
    Generate monthly date ranges for the last N months

    Args:
        months_back (int): Number of months to go back

    Returns:
        list: List of tuples (start_date, end_date) in MM/DD/YYYY format
    """
    date_ranges = []
    end_date = datetime.now()

    for i in range(months_back):
        # Calculate the start and end of each month
        current_month_end = end_date.replace(day=1) - timedelta(days=1) if i > 0 else end_date
        current_month_start = current_month_end.replace(day=1)

        if i == 0:
            # For the current month, use today as end date
            current_month_end = end_date

        start_str = current_month_start.strftime('%m/%d/%Y')
        end_str = current_month_end.strftime('%m/%d/%Y')

        date_ranges.append((start_str, end_str))

        # Move to previous month
        end_date = current_month_start - timedelta(days=1)

    return date_ranges

def collect_urls_parallel(query, target_urls=4000, num_workers=4, pages_per_month=50, months_back=6):
    """
    Collect URLs in parallel using date ranges

    Args:
        query (str): Search query
        target_urls (int): Target number of URLs to collect
        num_workers (int): Number of parallel workers
        pages_per_month (int): Maximum pages to fetch per month
        months_back (int): Number of months to search back

    Returns:
        pd.DataFrame: Combined DataFrame with all collected URLs
    """
    print(f"\nStarting parallel collection with date ranges...")
    print(f"Target: {target_urls} URLs")
    print(f"Workers: {num_workers}")
    print(f"Pages per month: {pages_per_month}")
    print(f"Months to search: {months_back}")

    # Generate date ranges
    date_ranges = generate_date_ranges(months_back)
    print(f"\nDate ranges to search:")
    for i, (start, end) in enumerate(date_ranges, 1):
        print(f"  {i}. {start} to {end}")

    all_data = []

    # Create batches (one per date range) with staggered delays
    batches = []
    for i, (start_date, end_date) in enumerate(date_ranges):
        initial_delay = i * 3  # 3 seconds between each worker start
        batches.append((query, start_date, end_date, pages_per_month, i + 1, initial_delay))

    print(f"\nTotal batches: {len(batches)}")
    print("Workers will start with staggered delays to avoid rate limits\n")

    # Execute in parallel
    with ThreadPoolExecutor(max_workers=num_workers) as executor:
        # Submit all tasks with staggered delays
        future_to_batch = {
            executor.submit(collect_urls_for_date_range, *batch): batch
            for batch in batches
        }

        # Collect results as they complete
        for future in as_completed(future_to_batch):
            batch = future_to_batch[future]
            try:
                data = future.result()
                all_data.extend(data)
                print(f"\n[Progress] Total collected so far: {len(all_data)} URLs\n")

            except Exception as e:
                print(f"Batch {batch[4]} generated an exception: {e}")

    # Convert to DataFrame
    df = pd.DataFrame(all_data)

    # Remove duplicates
    if len(df) > 0:
        print(f"\nRemoving duplicates...")
        original_count = len(df)
        df = df.drop_duplicates(subset=['link'], keep='first')
        print(f"Removed {original_count - len(df)} duplicates")

    # Limit to target
    if len(df) > target_urls:
        print(f"Limiting to target of {target_urls} URLs...")
        df = df.head(target_urls)

    return df

def save_to_multiple_files(df, output_folder, base_name, rows_per_file=500):
    """
    Save DataFrame to multiple CSV files

    Args:
        df (pd.DataFrame): DataFrame to save
        output_folder (str): Folder to save files
        base_name (str): Base name for files
        rows_per_file (int): Number of rows per file
    """
    # Create output folder if it doesn't exist
    os.makedirs(output_folder, exist_ok=True)

    total_files = (len(df) // rows_per_file) + (1 if len(df) % rows_per_file > 0 else 0)

    print(f"\nSaving to {total_files} files ({rows_per_file} rows each)...")

    file_paths = []
    for i in range(total_files):
        start_idx = i * rows_per_file
        end_idx = min((i + 1) * rows_per_file, len(df))

        df_chunk = df.iloc[start_idx:end_idx]

        file_name = f"{base_name}_part_{i+1:03d}.csv"
        file_path = os.path.join(output_folder, file_name)

        df_chunk.to_csv(file_path, index=False, encoding='utf-8')
        file_paths.append(file_path)

        print(f"Saved: {file_name} ({len(df_chunk)} rows)")

    # Also save a complete file
    complete_file = os.path.join(output_folder, f"{base_name}_complete.csv")
    df.to_csv(complete_file, index=False, encoding='utf-8')
    print(f"\nSaved complete file: {base_name}_complete.csv ({len(df)} rows)")

    return file_paths

if __name__ == "__main__":
    # Configuration
    search_query = "whoosh kereta cepat"
    target_urls = 4000
    num_workers = 3  # Number of parallel workers (reduced further to avoid rate limits)
    pages_per_month = 150  # Pages to fetch per month
    months_back = 6  # Search last 6 months
    rows_per_file = 500  # Rows per CSV file
    output_folder = "whoosh_urls_data"
    base_name = "whoosh_urls"

    print("="*70)
    print("URL Collector - Parallel Version with Date Ranges")
    print("Whoosh Kereta Cepat News Collection")
    print("="*70)

    start_time = time.time()

    # Collect URLs in parallel
    df = collect_urls_parallel(
        query=search_query,
        target_urls=target_urls,
        num_workers=num_workers,
        pages_per_month=pages_per_month,
        months_back=months_back
    )

    elapsed_time = time.time() - start_time

    print("\n" + "="*70)
    print(f"Collection completed in {elapsed_time:.2f} seconds")
    print(f"Total URLs collected: {len(df)}")
    print("="*70)

    if len(df) > 0:
        # Save to multiple files
        file_paths = save_to_multiple_files(
            df=df,
            output_folder=output_folder,
            base_name=base_name,
            rows_per_file=rows_per_file
        )

        # Display summary
        print("\n" + "="*70)
        print("Summary Statistics")
        print("="*70)
        print(f"Total URLs: {len(df)}")
        print(f"Unique URLs: {df['link'].nunique()}")
        print(f"Files created: {len(file_paths) + 1}")  # +1 for complete file
        print(f"Output folder: {output_folder}/")

        if 'date' in df.columns and len(df['date'].dropna()) > 0:
            print(f"\nDate range: {df['date'].min()} to {df['date'].max()}")

        if 'media' in df.columns:
            print("\nTop 10 media sources:")
            print(df['media'].value_counts().head(10))

        print("\nFirst 5 rows:")
        print(df[['title', 'date', 'media']].head())

        print("\n" + "="*70)
        print("Files saved in folder:", output_folder)
        print("="*70)
        print("\nNext steps:")
        print(f"1. Run clean_urls.py on the complete file:")
        print(f"   python clean_urls.py")
        print("2. Review and validate cleaned URLs")
        print("3. Run scraper on validated URLs")
        print("="*70)
    else:
        print("\nNo URLs collected. Please check your internet connection or try again.")
