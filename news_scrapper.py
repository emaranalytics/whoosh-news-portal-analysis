"""
Simple News Scraper using newspaper3k
Input: URL berita
Output: CSV dengan informasi artikel
"""

import json
import pandas as pd
import nltk
from newspaper import Article
from datetime import datetime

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
            'status': 'failed',
            'error': str(e)
        }

# Scrape artikel
url = 'https://www.suara.com/news/2025/10/28/154731/kpk-usut-dugaan-markup-proyek-whoosh-pdip-bu-mega-sudah-ingatkan-sejak-2015#goog_rewarded'
result = scrape_news(url)

# Convert to DataFrame
df = pd.DataFrame([result])

# Convert list fields to string for CSV
if 'authors' in df.columns:
    df['authors'] = df['authors'].apply(lambda x: ', '.join(x) if isinstance(x, list) and x else '')
if 'keywords' in df.columns:
    df['keywords'] = df['keywords'].apply(lambda x: ', '.join(x) if isinstance(x, list) and x else '')

# Save to CSV
csv_filename = 'news_result.csv'
df.to_csv(csv_filename, index=False, encoding='utf-8')

print(f"Successfully saved to {csv_filename}")
print("\nFirst 5 rows:")
print(df.head())
