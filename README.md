# Whoosh News Analysis Project

Comprehensive analysis of 4,000+ news articles about Indonesia's Whoosh high-speed train system.

## 📁 Project Structure

```
News Analysis/
├── news_scrapper.py                    # Original single-URL scraper
├── news_scrapper_parallel.py           # Parallel scraper for bulk processing
├── whoosh_analysis.py                  # Comprehensive analysis script
├── test_scraper.py                     # Test script for validation
├── ANALYSIS_SUMMARY.md                 # Executive summary of findings
├── README.md                           # This file
│
└── news_portal/
    ├── all_news_4000_random.csv        # Input: 4000 URLs to scrape
    ├── news_results_final.csv          # Output: All scraped articles (11MB)
    ├── failed_urls.csv                 # URLs that failed to scrape
    ├── news_results_intermediate_*.csv # Intermediate saves (every 100 articles)
    │
    ├── whoosh_analysis_comprehensive.png  # Main 9-panel visualization
    ├── whoosh_wordcloud.png               # Word cloud visualization
    └── whoosh_analysis_report.txt         # Detailed text report
```

## 🚀 Quick Start

### 1. Scraping News Articles

**Single URL:**
```bash
python news_scrapper.py
```

**Bulk Scraping (4000 URLs):**
```bash
python news_scrapper_parallel.py
```

**Test Before Full Run:**
```bash
python test_scraper.py
```

### 2. Running Analysis

```bash
python whoosh_analysis.py
```

## 📊 Key Results

- **Total URLs Processed:** 4,000
- **Successful Scrapes:** 2,777 (69.42%)
- **News Sources:** 22 unique domains
- **Time Period:** May 2015 - October 2025
- **Processing Time:** ~7 minutes (with 20 parallel workers)

## 🔍 Analysis Features

### Data Extraction
- Article title, text, summary
- Publication date and authors
- Keywords (automated NLP)
- Top images
- Source domain

### Visualizations Generated
1. **Top 10 News Sources** - Bar chart of article counts by domain
2. **Articles by Year** - Temporal trend analysis
3. **Text Length Distribution** - Content size analysis
4. **Topic Distribution** - Coverage by theme
5. **Publication Timeline** - Daily article frequency
6. **Top 15 Keywords** - Most mentioned terms
7. **Image Coverage** - Articles with/without images
8. **Text vs Summary Length** - Content characteristics
9. **Monthly Trends (2025)** - Recent coverage patterns
10. **Word Cloud** - Visual keyword representation

### Topics Analyzed
- Operations (penumpang, perjalanan)
- Finance/Investment (investasi, utang)
- Ticket/Pricing (tiket, harga, diskon)
- Infrastructure (stasiun, jalur, rute)
- Government/Politics (jokowi, prabowo)
- KPK/Corruption (kpk, korupsi, markup)
- Issues/Problems (gangguan, insiden)

## 📈 Key Findings

### Top News Sources
1. **finance.detik.com** - 640 articles (23.05%)
2. **cnnindonesia.com** - 589 articles (21.21%)
3. **news.detik.com** - 385 articles (13.86%)

### Coverage Growth
- **2015-2022:** 13 articles (planning phase)
- **2023:** 348 articles (construction)
- **2024:** 909 articles (launch year)
- **2025:** 1,234 articles (operational phase)

### Most Covered Topics
1. Operations - 551 articles (19.84%)
2. Finance/Investment - 402 articles (14.48%)
3. Ticket/Pricing - 335 articles (12.06%)

### Top Keywords
1. **whoosh** - 2,011 mentions
2. **kereta** - 1,574 mentions
3. **cepat** - 1,195 mentions
4. **penumpang** - 674 mentions
5. **utang** - 355 mentions

## 🛠️ Technical Stack

```python
# Core Libraries
pandas              # Data manipulation
numpy               # Numerical operations
newspaper3k         # Web scraping
nltk                # Natural language processing

# Visualization
matplotlib          # Base plotting
seaborn            # Statistical visualizations
wordcloud          # Word cloud generation

# Performance
concurrent.futures # Parallel processing
tqdm               # Progress bars
```

## ⚙️ Configuration

### Scraping Parameters
```python
max_workers = 20              # Parallel threads
intermediate_save = 100        # Save every N articles
timeout = 120                  # Request timeout (seconds)
```

### Analysis Parameters
```python
wordcloud_max_words = 100      # Top N words in cloud
sample_size = 1000             # For scatter plots
```

## 📋 Usage Examples

### Custom URL List
```python
from news_scrapper_parallel import scrape_urls_parallel

urls = ['https://example.com/article1', 'https://example.com/article2']
df = scrape_urls_parallel(urls, max_workers=10, output_dir='output')
```

### Custom Analysis
```python
import pandas as pd
from whoosh_analysis import analyze_basic_statistics

df = pd.read_csv('news_portal/news_results_final.csv')
stats = analyze_basic_statistics(df)
```

## 🔧 Troubleshooting

### Common Issues

**1. Module Not Found Error**
```bash
pip install newspaper3k pandas nltk matplotlib seaborn wordcloud tqdm
```

**2. NLTK Data Missing**
```python
import nltk
nltk.download('punkt_tab')
```

**3. Memory Issues**
- Reduce `max_workers` (try 10 instead of 20)
- Process data in smaller batches
- Use `intermediate_save` for checkpointing

**4. Failed URLs**
- Check `news_portal/failed_urls.csv` for errors
- Common causes: 502/503 errors, paywalls, deleted articles
- Retry failed URLs separately

## 📊 Output Files

### CSV Files
- **news_results_final.csv** - Complete dataset (11MB)
  - Columns: url, title, authors, publish_date, top_image, text, summary, keywords, status, error

### Visualizations
- **whoosh_analysis_comprehensive.png** (815KB)
  - 9-panel dashboard with all key metrics

- **whoosh_wordcloud.png** (4.2MB)
  - High-resolution word cloud

### Reports
- **whoosh_analysis_report.txt** (5.4KB)
  - Detailed text report with statistics

- **ANALYSIS_SUMMARY.md** (6.1KB)
  - Executive summary with insights

## 🎯 Future Enhancements

1. **Sentiment Analysis** - Classify article sentiment
2. **Entity Recognition** - Extract people, organizations, locations
3. **Topic Modeling** - LDA/LSA for automatic topic discovery
4. **Time Series Analysis** - Predict future coverage trends
5. **Network Analysis** - Co-occurrence of keywords
6. **Comparative Analysis** - Compare with other infrastructure projects

## 📝 Notes

- Scraping respects robots.txt and uses reasonable delays
- Success rate ~70% is typical for large-scale web scraping
- Some Indonesian stopwords are filtered in analysis
- Dates are normalized to handle various formats
- All text is UTF-8 encoded

## 🤝 Contributing

To extend this analysis:
1. Modify `whoosh_analysis.py` for custom metrics
2. Add new topics in `analyze_sentiment_topics()` function
3. Create custom visualizations using the DataFrame
4. Export data for other tools (R, Tableau, etc.)

## 📧 Support

For issues or questions:
1. Check the troubleshooting section
2. Review error logs in failed_urls.csv
3. Verify input data format matches expected structure

---

**Last Updated:** October 31, 2025
**Status:** Analysis Complete ✅
**Total Runtime:** ~10 minutes (scraping + analysis)
