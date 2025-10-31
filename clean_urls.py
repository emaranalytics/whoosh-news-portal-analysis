"""
URL Cleaner - Clean and filter URLs from Google News
- Remove tracking parameters (&ved=...)
- Exclude YouTube URLs
- Remove duplicates
"""

import pandas as pd
from urllib.parse import urlparse

def clean_url(url):
    """
    Clean URL by removing tracking parameters

    Args:
        url (str): Original URL with tracking parameters

    Returns:
        str: Cleaned URL without tracking parameters
    """
    if not url or pd.isna(url):
        return ''

    # Remove everything after &ved=
    if '&ved=' in url:
        url = url.split('&ved=')[0]

    # Remove everything after ?ved=
    if '?ved=' in url:
        url = url.split('?ved=')[0]

    return url.strip()

def is_youtube_url(url):
    """
    Check if URL is from YouTube

    Args:
        url (str): URL to check

    Returns:
        bool: True if YouTube URL, False otherwise
    """
    if not url or pd.isna(url):
        return False

    youtube_domains = ['youtube.com', 'youtu.be', 'm.youtube.com']

    try:
        parsed = urlparse(url)
        domain = parsed.netloc.lower()

        # Remove www. prefix
        if domain.startswith('www.'):
            domain = domain[4:]

        return any(yt_domain in domain for yt_domain in youtube_domains)
    except:
        return 'youtube' in url.lower()

def clean_urls_dataframe(input_file, output_file):
    """
    Clean URLs in CSV file

    Args:
        input_file (str): Input CSV file path
        output_file (str): Output CSV file path

    Returns:
        pd.DataFrame: Cleaned DataFrame
    """
    print(f"Reading URLs from {input_file}...")
    df = pd.read_csv(input_file)

    print(f"Original data: {len(df)} rows")

    # Clean URLs
    print("\nCleaning URLs...")
    df['cleaned_link'] = df['link'].apply(clean_url)

    # Filter out YouTube URLs
    print("Filtering out YouTube URLs...")
    df['is_youtube'] = df['cleaned_link'].apply(is_youtube_url)
    youtube_count = df['is_youtube'].sum()
    print(f"Found {youtube_count} YouTube URLs")

    df_filtered = df[~df['is_youtube']].copy()
    print(f"After filtering: {len(df_filtered)} rows")

    # Remove duplicates based on cleaned_link
    print("\nRemoving duplicate URLs...")
    df_filtered = df_filtered.drop_duplicates(subset=['cleaned_link'], keep='first')
    print(f"After removing duplicates: {len(df_filtered)} rows")

    # Remove empty URLs
    print("Removing empty URLs...")
    df_filtered = df_filtered[df_filtered['cleaned_link'].str.strip() != '']
    print(f"After removing empty URLs: {len(df_filtered)} rows")

    # Create final dataframe with relevant columns
    df_final = df_filtered[['title', 'date', 'desc', 'cleaned_link', 'media', 'page']].copy()
    df_final.rename(columns={'cleaned_link': 'link'}, inplace=True)

    # Save to CSV
    df_final.to_csv(output_file, index=False, encoding='utf-8')

    return df_final

if __name__ == "__main__":
    # Configuration
    input_file = "whoosh_urls.csv"
    output_file = "whoosh_urls_cleaned.csv"

    print("="*60)
    print("URL Cleaner - Remove tracking params & YouTube links")
    print("="*60)

    # Clean URLs
    df_clean = clean_urls_dataframe(input_file, output_file)

    print("\n" + "="*60)
    print(f"Successfully cleaned and saved to {output_file}")
    print("="*60)

    # Display summary
    print("\nSummary:")
    print(f"Total cleaned URLs: {len(df_clean)}")
    print(f"Unique URLs: {df_clean['link'].nunique()}")

    if len(df_clean) > 0:
        print("\nTop 5 media sources:")
        print(df_clean['media'].value_counts().head())

        print("\nFirst 10 cleaned URLs:")
        for i, row in df_clean.head(10).iterrows():
            print(f"{i+1}. {row['title'][:50]}...")
            print(f"   {row['link']}")

        print(f"\nLast 5 rows preview:")
        print(df_clean[['title', 'media', 'link']].tail())

    print("\n" + "="*60)
    print("Next steps:")
    print("1. Review whoosh_urls_cleaned.csv")
    print("2. Manually remove any irrelevant URLs if needed")
    print("3. Run the scraper on these cleaned URLs")
    print("="*60)
