"""
Parallel News Scraper using newspaper3k
Input: CSV file with URLs
Output: CSV with article information
Processes 4000 URLs in parallel with progress tracking
"""

import json
import pandas as pd
import nltk
from newspaper import Article
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm
import time
import os

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab', quiet=True)

def scrape_news(url):
    """
    Scrape artikel berita dari URL yang diberikan

    Args:
        url (str): Link artikel berita

    Returns:
        dict: Data artikel dalam format dictionary
    """
    try:
        # Inisialisasi Article object
        article = Article(url)

        # Download konten artikel
        article.download()

        # Parse artikel
        article.parse()

        # Lakukan NLP processing (keywords, summary)
        article.nlp()

        # Ambil data artikel
        data = {
            'url': article.canonical_link or url,
            'title': article.title,
            'authors': article.authors,
            'publish_date': str(article.publish_date) if article.publish_date else datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'top_image': article.top_image,
            'text': article.text,
            'summary': article.summary,
            'keywords': article.keywords,
            'status': 'success',
            'error': ''
        }

        return data

    except Exception as e:
        return {
            'url': url,
            'title': '',
            'authors': [],
            'publish_date': '',
            'top_image': '',
            'text': '',
            'summary': '',
            'keywords': [],
            'status': 'failed',
            'error': str(e)
        }

def scrape_urls_parallel(urls, max_workers=20, output_dir='news_portal'):
    """
    Scrape multiple URLs in parallel

    Args:
        urls (list): List of URLs to scrape
        max_workers (int): Maximum number of parallel workers
        output_dir (str): Directory to save results

    Returns:
        pd.DataFrame: DataFrame with all scraped results
    """
    results = []

    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)

    print(f"Starting to scrape {len(urls)} URLs with {max_workers} parallel workers...")
    print(f"Results will be saved to: {output_dir}/")

    # Use ThreadPoolExecutor for parallel processing
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        future_to_url = {executor.submit(scrape_news, url): url for url in urls}

        # Process completed tasks with progress bar
        with tqdm(total=len(urls), desc="Scraping progress") as pbar:
            for future in as_completed(future_to_url):
                result = future.result()
                results.append(result)
                pbar.update(1)

                # Save intermediate results every 100 articles
                if len(results) % 100 == 0:
                    save_intermediate_results(results, output_dir, len(results))

    # Convert to DataFrame
    df = pd.DataFrame(results)

    # Convert list fields to string for CSV
    if 'authors' in df.columns:
        df['authors'] = df['authors'].apply(lambda x: ', '.join(x) if isinstance(x, list) and x else '')
    if 'keywords' in df.columns:
        df['keywords'] = df['keywords'].apply(lambda x: ', '.join(x) if isinstance(x, list) and x else '')

    return df

def save_intermediate_results(results, output_dir, count):
    """
    Save intermediate results to CSV

    Args:
        results (list): List of result dictionaries
        output_dir (str): Directory to save results
        count (int): Number of results processed
    """
    df = pd.DataFrame(results)

    # Convert list fields to string for CSV
    if 'authors' in df.columns:
        df['authors'] = df['authors'].apply(lambda x: ', '.join(x) if isinstance(x, list) and x else '')
    if 'keywords' in df.columns:
        df['keywords'] = df['keywords'].apply(lambda x: ', '.join(x) if isinstance(x, list) and x else '')

    filename = f"{output_dir}/news_results_intermediate_{count}.csv"
    df.to_csv(filename, index=False, encoding='utf-8')
    print(f"\nIntermediate results saved: {filename}")

def main():
    """Main function to run the scraper"""

    # Read URLs from CSV
    input_csv = 'news_portal/all_news_4000_random.csv'
    print(f"Reading URLs from: {input_csv}")

    df_urls = pd.read_csv(input_csv)
    urls = df_urls['URL'].tolist()

    print(f"Found {len(urls)} URLs to scrape")

    # Start time
    start_time = time.time()

    # Scrape all URLs in parallel
    df_results = scrape_urls_parallel(
        urls=urls,
        max_workers=20,  # Adjust based on your system and network capacity
        output_dir='news_portal'
    )

    # Calculate statistics
    elapsed_time = time.time() - start_time
    success_count = len(df_results[df_results['status'] == 'success'])
    failed_count = len(df_results[df_results['status'] == 'failed'])

    # Save final results
    output_filename = 'news_portal/news_results_final.csv'
    df_results.to_csv(output_filename, index=False, encoding='utf-8')

    # Save failed URLs separately for retry
    df_failed = df_results[df_results['status'] == 'failed'][['url', 'error']]
    if len(df_failed) > 0:
        failed_filename = 'news_portal/failed_urls.csv'
        df_failed.to_csv(failed_filename, index=False, encoding='utf-8')
        print(f"\nFailed URLs saved to: {failed_filename}")

    # Print summary
    print("\n" + "="*60)
    print("SCRAPING COMPLETED!")
    print("="*60)
    print(f"Total URLs processed: {len(urls)}")
    print(f"Successful: {success_count} ({success_count/len(urls)*100:.2f}%)")
    print(f"Failed: {failed_count} ({failed_count/len(urls)*100:.2f}%)")
    print(f"Time elapsed: {elapsed_time:.2f} seconds ({elapsed_time/60:.2f} minutes)")
    print(f"Average time per URL: {elapsed_time/len(urls):.2f} seconds")
    print(f"\nFinal results saved to: {output_filename}")
    print("="*60)

    # Display sample results
    print("\nSample of successful results (first 3):")
    successful_df = df_results[df_results['status'] == 'success'].head(3)
    for idx, row in successful_df.iterrows():
        print(f"\nURL: {row['url']}")
        print(f"Title: {row['title'][:100]}...")
        print(f"Text length: {len(row['text'])} characters")

if __name__ == "__main__":
    main()
