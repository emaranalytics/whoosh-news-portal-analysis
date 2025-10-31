"""
Bulk News Scraper - Search and scrape multiple news articles
Topic: Whoosh Kereta Cepat
Output: CSV with all scraped articles
"""

import pandas as pd
import nltk
from newspaper import Article
from datetime import datetime
import time
from GoogleNews import GoogleNews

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
            'status': 'success'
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

def search_news_urls(query, num_results=100):
    """
    Search for news URLs using GoogleNews library

    Args:
        query (str): Search query
        num_results (int): Number of URLs to retrieve

    Returns:
        list: List of URLs
    """
    print(f"Searching for '{query}'...")
    urls = []

    try:
        # Initialize GoogleNews
        googlenews = GoogleNews(lang='id', region='ID', period='1y')

        # Search for the query
        googlenews.search(query)

        # Get results
        results = googlenews.results()

        print(f"Found {len(results)} articles from GoogleNews")

        # Extract URLs
        for result in results[:num_results]:
            if 'link' in result and result['link']:
                url = result['link']
                if url not in urls:
                    urls.append(url)
                    print(f"Found: {result.get('title', 'No title')} - {url}")

        # If we need more results, get from additional pages
        page = 2
        while len(urls) < num_results and page <= 10:  # Limit to 10 pages
            try:
                googlenews.get_page(page)
                results = googlenews.results()

                for result in results:
                    if 'link' in result and result['link']:
                        url = result['link']
                        if url not in urls:
                            urls.append(url)
                            print(f"Found: {result.get('title', 'No title')} - {url}")

                        if len(urls) >= num_results:
                            break

                page += 1
                time.sleep(1)  # Be polite

            except Exception as e:
                print(f"Error getting page {page}: {e}")
                break

    except Exception as e:
        print(f"Error during search: {e}")

    print(f"\nTotal URLs found: {len(urls)}")
    return urls

def bulk_scrape_news(query, num_articles=100):
    """
    Search and scrape multiple news articles

    Args:
        query (str): Search query
        num_articles (int): Number of articles to scrape

    Returns:
        pd.DataFrame: DataFrame containing all scraped articles
    """
    # Search for URLs
    urls = search_news_urls(query, num_articles)

    # Scrape each URL
    results = []
    print(f"\nStarting to scrape {len(urls)} articles...")

    for i, url in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}] Scraping: {url}")
        result = scrape_news(url)
        results.append(result)
        time.sleep(2)  # Be polite to websites

    # Convert to DataFrame
    df = pd.DataFrame(results)

    # Convert list fields to string for CSV
    if 'authors' in df.columns:
        df['authors'] = df['authors'].apply(lambda x: ', '.join(x) if isinstance(x, list) and x else '')
    if 'keywords' in df.columns:
        df['keywords'] = df['keywords'].apply(lambda x: ', '.join(x) if isinstance(x, list) and x else '')

    return df

if __name__ == "__main__":
    # Configuration
    search_query = "whoosh kereta cepat"
    num_articles = 100  # Number of articles to scrape
    output_file = "whoosh_news_bulk.csv"

    print("="*60)
    print("Bulk News Scraper - Whoosh Kereta Cepat")
    print("="*60)

    # Scrape articles
    df = bulk_scrape_news(search_query, num_articles)

    # Save to CSV
    df.to_csv(output_file, index=False, encoding='utf-8')

    print("\n" + "="*60)
    print(f"Successfully saved {len(df)} articles to {output_file}")
    print("="*60)

    # Display summary
    print("\nSummary:")
    print(f"Total articles: {len(df)}")

    if len(df) > 0 and 'status' in df.columns:
        print(f"Successful: {len(df[df['status'] == 'success'])}")
        print(f"Failed: {len(df[df['status'] == 'failed'])}")

        print("\nFirst 5 rows:")
        if 'title' in df.columns:
            print(df[['url', 'title', 'status']].head())
        else:
            print(df.head())
    else:
        print("No articles were scraped.")
