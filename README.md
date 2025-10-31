# Whoosh News Analysis Project

> Comprehensive analysis of Indonesian news coverage about Whoosh (Kereta Cepat Indonesia) from 7 major news portals

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Selenium](https://img.shields.io/badge/Selenium-4.0+-green.svg)](https://www.selenium.dev/)
[![Status](https://img.shields.io/badge/Status-Complete-success.svg)]()

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Project Workflow](#-project-workflow)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Installation](#-installation)
- [Usage Guide](#-usage-guide)
- [Data Statistics](#-data-statistics)
- [Analysis Results](#-analysis-results)
- [Key Findings](#-key-findings)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)

---

## 🎯 Overview

This project analyzes **news coverage about Whoosh (Indonesia's High-Speed Train)** from 7 major Indonesian news portals. The analysis pipeline includes:

1. **Web Scraping** - Collecting article URLs using Selenium
2. **Data Enhancement** - Extracting full article content using newspaper3k
3. **Comprehensive Analysis** - Analyzing trends, topics, and keywords
4. **Visualization** - Generating charts, word clouds, and reports

### News Sources Analyzed

| Portal | URLs Collected | Domain |
|--------|----------------|--------|
| **Detik.com** | 826 | finance.detik.com, news.detik.com |
| **Kumparan** | 520 | kumparan.com |
| **CNN Indonesia** | 326 | cnnindonesia.com |
| **Kompas** | 150 | kompas.com |
| **Tribunnews** | 97 | tribunnews.com |
| **Liputan 6** | 100 | liputan6.com |
| **Tempo** | 51 | tempo.co |
| **TOTAL** | **2,070** | 7 major portals |

---

## 🔄 Project Workflow

```mermaid
graph TB
    A[Start] --> B[Selenium Web Scraping]
    B --> C{7 News Portals}

    C --> D1[CNN Indonesia]
    C --> D2[Detik.com]
    C --> D3[Kompas]
    C --> D4[Kumparan]
    C --> D5[Liputan 6]
    C --> D6[Tempo]
    C --> D7[Tribunnews]

    D1 & D2 & D3 & D4 & D5 & D6 & D7 --> E[URLs Storage]

    E --> F[CSV Format<br/>news_portal/scrapped_urls/csv_version/]
    E --> G[TXT Format<br/>news_portal/scrapped_urls/txt_version/]

    F --> H[Parallel News Scraper<br/>news_scrapper_parallel.py]

    H --> I{Article Extraction}

    I --> J[Successful<br/>news_results_final.csv<br/>2,777 articles]
    I --> K[Failed<br/>failed_urls.csv<br/>1,223 URLs]

    J --> L[Whoosh Analysis<br/>whoosh_analysis.py]

    L --> M[Analysis Results]

    M --> N[Visualizations<br/>whoosh_analysis_comprehensive.png<br/>whoosh_wordcloud.png]
    M --> O[Text Report<br/>whoosh_analysis_report.txt]
    M --> P[Summary<br/>ANALYSIS_SUMMARY.md]

    N & O & P --> Q[End]

    style B fill:#e1f5ff
    style H fill:#ffe1f5
    style L fill:#f5ffe1
    style M fill:#ffe1e1
```

---

## 🛠️ Tech Stack

### Core Technologies

| Category | Technology | Purpose |
|----------|-----------|---------|
| **Language** | Python 3.8+ | Main programming language |
| **Web Scraping** | Selenium + undetected-chromedriver | Bypass anti-bot protection |
| **Article Extraction** | newspaper3k | Extract article content, keywords, summaries |
| **Data Processing** | pandas, numpy | Data manipulation and analysis |
| **Text Processing** | NLTK | Natural language processing |
| **Visualization** | matplotlib, seaborn, wordcloud | Generate charts and visualizations |
| **Concurrency** | ThreadPoolExecutor | Parallel article scraping |
| **Progress Tracking** | tqdm | Progress bars for long operations |

### Complete Dependencies

```
# Web Scraping
selenium>=4.0.0
undetected-chromedriver>=3.5.0
playwright>=1.40.0

# Article Processing
newspaper3k>=0.2.8
nltk>=3.8.0

# Data Analysis
pandas>=2.0.0
numpy>=1.24.0

# Visualization
matplotlib>=3.7.0
seaborn>=0.12.0
wordcloud>=1.9.0

# Utilities
tqdm>=4.65.0
```

---

## 📁 Project Structure

```
News Analysis/
│
├── 📂 selenium_scrapper/              # Selenium-based web scrapers
│   ├── scrape_cnnindonesia_selenium.py
│   ├── scrape_detik_selenium.py
│   ├── scrape_kompas_selenium.py
│   ├── scrape_kumparan_selenium.py
│   ├── scrape_liputan6_selenium.py
│   ├── scrape_tempo_selenium.py
│   └── scrape_tribunnews_selenium.py
│
├── 📂 news_portal/                    # Data storage
│   ├── 📂 scrapped_urls/
│   │   ├── 📂 csv_version/           # URL lists in CSV format
│   │   │   ├── cnnindonesia_whoosh_urls.csv (326 URLs)
│   │   │   ├── detik_whoosh_urls.csv (826 URLs)
│   │   │   ├── kompas_whoosh_urls.csv (150 URLs)
│   │   │   ├── kumparan_whoosh_urls.csv (520 URLs)
│   │   │   ├── liputan6_whoosh_urls.csv (100 URLs)
│   │   │   ├── tempo_whoosh_urls.csv (51 URLs)
│   │   │   └── tribunnews_whoosh_urls.csv (97 URLs)
│   │   │
│   │   └── 📂 txt_version/           # URL lists in TXT format
│   │       └── [same files as csv_version but .txt]
│   │
│   ├── news_results_final.csv         # Final dataset (11MB, 2,777 articles)
│   └── failed_urls.csv                # Failed scrapes (1,223 URLs)
│
├── 📂 analysis_results/               # Analysis outputs
│   ├── whoosh_analysis_comprehensive.png  (815KB)
│   ├── whoosh_wordcloud.png               (4.2MB)
│   └── whoosh_analysis_report.txt         (5.4KB)
│
├── 📄 news_scrapper_parallel.py       # Parallel article scraper
├── 📄 whoosh_analysis.py              # Comprehensive analysis script
├── 📄 test_scraper.py                 # Testing script
│
├── 📄 ANALYSIS_SUMMARY.md             # Executive summary
├── 📄 README.md                       # This file
└── 📄 requirements.txt                # Python dependencies
```

---

## 💻 Installation

### 1. Clone or Download the Project

```bash
cd "whoosh-news-portal-analysis"
```

### 2. Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Linux/Mac:
source venv/bin/activate
# Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Download NLTK Data

```python
import nltk
nltk.download('punkt_tab')
```

### 5. Install Chrome Browser

Make sure you have Google Chrome installed (required for Selenium scrapers).

---

## 📖 Usage Guide

### Phase 1: Scraping URLs from News Portals

Each news portal has its dedicated scraper in `selenium_scrapper/` directory.

#### Example: Scraping CNN Indonesia

```bash
cd selenium_scrapper
python scrape_cnnindonesia_selenium.py
```

**Configuration (inside script):**
```python
SEARCH_QUERY = "whoosh"
START_PAGE = 1
MAX_PAGES = 33
HEADLESS = False  # Set True for background mode
```

**Output:**
- `news_portal/scrapped_urls/csv_version/cnnindonesia_whoosh_urls.csv`
- `news_portal/scrapped_urls/txt_version/cnnindonesia_whoosh_urls.txt`

#### Run All Scrapers

```bash
# CNN Indonesia
python selenium_scrapper/scrape_cnnindonesia_selenium.py

# Detik
python selenium_scrapper/scrape_detik_selenium.py

# Kompas
python selenium_scrapper/scrape_kompas_selenium.py

# Kumparan
python selenium_scrapper/scrape_kumparan_selenium.py

# Liputan 6
python selenium_scrapper/scrape_liputan6_selenium.py

# Tempo
python selenium_scrapper/scrape_tempo_selenium.py

# Tribunnews
python selenium_scrapper/scrape_tribunnews_selenium.py
```

### Phase 2: Extract Article Content

After collecting URLs, use the parallel scraper to extract full article content.

```bash
python news_scrapper_parallel.py
```

**Configuration:**
```python
input_csv = 'news_portal/all_news_4000_random.csv'
max_workers = 20  # Parallel threads
output_dir = 'news_portal'
```

**Process:**
- Reads URLs from CSV
- Downloads article content using newspaper3k
- Extracts: title, text, summary, keywords, images, publish date
- Saves intermediate results every 100 articles
- ~7 minutes for 4,000 URLs with 20 workers

**Output:**
- `news_portal/news_results_final.csv` - Successful scrapes (2,777 articles)
- `news_portal/failed_urls.csv` - Failed URLs with error messages

### Phase 3: Run Comprehensive Analysis

```bash
python whoosh_analysis.py
```

**Analysis Includes:**
- Basic statistics (article counts, dates, lengths)
- Top news sources analysis
- Temporal trends (yearly, monthly)
- Keyword extraction and frequency
- Topic distribution analysis
- Visualizations (9-panel dashboard + word cloud)
- Detailed text report

**Output:**
- `analysis_results/whoosh_analysis_comprehensive.png` - Main dashboard
- `analysis_results/whoosh_wordcloud.png` - Word cloud
- `analysis_results/whoosh_analysis_report.txt` - Text report
- `ANALYSIS_SUMMARY.md` - Executive summary

### Phase 4: Review Results

Check the analysis summary:
```bash
cat ANALYSIS_SUMMARY.md
```

View visualizations:
- Open `analysis_results/whoosh_analysis_comprehensive.png`
- Open `analysis_results/whoosh_wordcloud.png`

---

## 📊 Data Statistics

### Scraping Performance

| Metric | Value |
|--------|-------|
| **Total URLs Attempted** | 4,000 |
| **Successful Scrapes** | 2,777 (69.42%) |
| **Failed Scrapes** | 1,223 (30.58%) |
| **Processing Time** | ~7 minutes |
| **Parallel Workers** | 20 |
| **Final Dataset Size** | 11 MB |

### Article Characteristics

| Attribute | Statistics |
|-----------|-----------|
| **Average Article Length** | 2,576 characters |
| **Median Article Length** | 2,349 characters |
| **Shortest Article** | ~100 characters |
| **Longest Article** | ~15,000 characters |
| **Average Summary Length** | 702 characters |
| **Articles with Images** | 100% |
| **Articles with Keywords** | 2,777 (100%) |

### Temporal Coverage

| Period | Articles | Percentage |
|--------|----------|-----------|
| **2015-2022** | 13 | 0.47% |
| **2023** | 348 | 12.53% |
| **2024** | 909 | 32.73% |
| **2025** | 1,234 | 44.44% |
| **Unknown** | 273 | 9.83% |

---

## 🎨 Analysis Results

### Visualizations Generated

#### 1. Comprehensive Dashboard (9 Panels)

`analysis_results/whoosh_analysis_comprehensive.png`

Contains:
1. **Top 10 News Sources** - Bar chart
2. **Articles by Year** - Temporal trend
3. **Text Length Distribution** - Histogram
4. **Topic Distribution** - Horizontal bar chart
5. **Publication Timeline** - Time series
6. **Top 15 Keywords** - Bar chart
7. **Image Coverage** - Pie chart
8. **Text vs Summary Length** - Scatter plot
9. **Monthly Trends (2025)** - Bar chart

#### 2. Word Cloud

`analysis_results/whoosh_wordcloud.png`

- High-resolution visualization
- Top 100 most frequent words
- Indonesian stopwords filtered
- Viridis color scheme

### Topics Analyzed

| Topic | Keywords | Articles | % |
|-------|----------|----------|---|
| **Operations** | penumpang, perjalanan, operasional | 551 | 19.84% |
| **Finance/Investment** | investasi, utang, biaya | 402 | 14.48% |
| **Ticket/Pricing** | tiket, harga, diskon | 335 | 12.06% |
| **Infrastructure** | infrastruktur, stasiun, jalur | 316 | 11.38% |
| **Government/Politics** | jokowi, prabowo, menteri | 251 | 9.04% |
| **KPK/Corruption** | kpk, korupsi, markup | 141 | 5.08% |
| **Issues/Problems** | masalah, gangguan, insiden | 69 | 2.48% |

### Top Keywords

| Rank | Keyword | Mentions |
|------|---------|----------|
| 1 | whoosh | 2,011 |
| 2 | kereta (train) | 1,574 |
| 3 | cepat (fast) | 1,195 |
| 4 | penumpang (passengers) | 674 |
| 5 | stasiun (station) | 487 |
| 6 | perjalanan (journey) | 487 |
| 7 | kcic (operator) | 468 |
| 8 | proyek (project) | 378 |
| 9 | utang (debt) | 355 |
| 10 | tiket (ticket) | 347 |

---

## 💡 Key Findings

### 1. Media Dominance

**Detik Network** (finance.detik.com + news.detik.com) dominates coverage with:
- 1,025 articles (36.91% of total)
- Strongest focus on financial and operational aspects

### 2. Coverage Growth Pattern

- **2023:** Construction phase - 348 articles
- **2024:** Launch year - 909 articles (261% increase)
- **2025:** Operational maturity - 1,234 articles (36% increase)
- **October 2025:** Peak month with 545 articles (KPK investigation)

### 3. Major Narratives

**Positive Narratives:**
- Technological achievement (high-speed rail infrastructure)
- Operational success (ridership growth)
- Public accessibility (promotions, discounts)

**Critical Narratives:**
- Financial burden (355 mentions of "utang"/debt)
- Corruption concerns (141 articles on KPK investigation)
- Political symbolism (251 articles on government/politics)

### 4. Public Interest Areas

- **Operations:** 19.84% - Highest interest in ridership and trips
- **Finance:** 14.48% - Strong focus on investment and debt
- **Pricing:** 12.06% - Public concern about affordability

### 5. Controversy Timeline

- **Early 2025:** Focus on operations and ridership
- **October 2025:** Spike in coverage (545 articles) correlating with KPK corruption investigation
- Represents shift from celebration to scrutiny

---

## 🔧 Troubleshooting

### Common Issues

#### 1. Module Not Found Error

```bash
pip install newspaper3k pandas nltk matplotlib seaborn wordcloud tqdm selenium undetected-chromedriver
```

#### 2. NLTK Data Missing

```python
import nltk
nltk.download('punkt_tab')
```

#### 3. Selenium/ChromeDriver Issues

- Ensure Chrome browser is installed
- Update Chrome to latest version
- undetected-chromedriver auto-downloads compatible driver

```bash
pip install --upgrade undetected-chromedriver
```

#### 4. Memory Issues During Scraping

- Reduce `max_workers` (try 10 instead of 20)
- Process data in smaller batches
- Monitor with `htop` or Task Manager

#### 5. Failed URLs High Rate

Check `news_portal/failed_urls.csv` for:
- 502/503 server errors (retry later)
- Paywalls (expected, exclude)
- Deleted articles (cannot recover)
- Timeout errors (increase timeout parameter)

#### 6. Analysis Script Errors

Ensure input file exists:
```bash
ls -lh news_portal/news_results_final.csv
```

Create output directory:
```bash
mkdir -p analysis_results
```

---

## 🎯 Advanced Usage

### Custom URL List

```python
from news_scrapper_parallel import scrape_urls_parallel

urls = ['https://example.com/article1', 'https://example.com/article2']
df = scrape_urls_parallel(
    urls=urls,
    max_workers=10,
    output_dir='custom_output'
)
```

### Custom Analysis

```python
import pandas as pd
from whoosh_analysis import analyze_basic_statistics, create_visualizations

# Load data
df = pd.read_csv('news_portal/news_results_final.csv')

# Run specific analysis
stats = analyze_basic_statistics(df)
print(stats)
```

### Merge Multiple CSV Files

```python
import pandas as pd
import glob

# Read all CSV files from scrapped_urls
csv_files = glob.glob('news_portal/scrapped_urls/csv_version/*.csv')
df_list = [pd.read_csv(file) for file in csv_files]

# Combine
df_combined = pd.concat(df_list, ignore_index=True)
df_combined.to_csv('all_urls_combined.csv', index=False)
```

---

## 🚀 Future Enhancements

### Planned Features

1. **Sentiment Analysis** - Classify articles as positive/negative/neutral
2. **Named Entity Recognition (NER)** - Extract people, organizations, locations
3. **Topic Modeling** - LDA/LSA for automatic topic discovery
4. **Time Series Forecasting** - Predict future coverage trends
5. **Network Analysis** - Co-occurrence of keywords and entities
6. **Comparative Analysis** - Compare with other infrastructure projects
7. **Interactive Dashboard** - Streamlit or Dash web application
8. **Real-time Monitoring** - Schedule periodic scraping

### Suggested Extensions

- Export to other formats (JSON, Parquet, SQLite)
- Integration with social media sentiment (Twitter/X)
- Correlation with economic indicators
- Multi-language support
- API endpoint for data access

---

## 📝 Notes

### Best Practices

- Scraping respects robots.txt and uses reasonable delays
- Success rate ~70% is typical for large-scale web scraping
- Some Indonesian stopwords are filtered in analysis
- Dates are normalized to handle various formats
- All text is UTF-8 encoded
- Intermediate saves prevent data loss

### Ethical Considerations

- Only scrapes publicly available content
- Respects website rate limits
- No personal data collection
- For research/educational purposes only
- Cite original sources when using data

### Data Quality

- **Completeness:** All successful articles have full metadata
- **Accuracy:** Automated extraction may have minor errors
- **Timeliness:** Dataset covers 10+ years (2015-2025)
- **Representativeness:** 7 major news sources, 2,777 articles

---

## 🤝 Contributing

### How to Extend This Project

1. **Add New News Portal:**
   - Create scraper in `selenium_scrapper/`
   - Follow existing scraper patterns
   - Update this README with new source

2. **Add New Analysis:**
   - Modify `whoosh_analysis.py`
   - Add custom metrics and visualizations
   - Update `ANALYSIS_SUMMARY.md`

3. **Improve Scraping:**
   - Optimize selectors
   - Add error handling
   - Implement retry logic

4. **Enhance Visualization:**
   - Create interactive plots (Plotly)
   - Build dashboard (Streamlit)
   - Export to BI tools (Tableau, Power BI)

---

## 📧 Support

### Resources

- **Python Documentation:** https://docs.python.org/3/
- **Selenium Docs:** https://selenium-python.readthedocs.io/
- **newspaper3k Docs:** https://newspaper.readthedocs.io/
- **pandas Guide:** https://pandas.pydata.org/docs/

### Getting Help

1. Check [Troubleshooting](#-troubleshooting) section
2. Review error logs in `failed_urls.csv`
3. Verify input data format matches expected structure
4. Check Python and library versions

---

## 📜 License

This project is for **educational and research purposes** only.

- Data scraped from public news websites
- Respects copyright of original content
- Not for commercial use
- Cite sources when using data

---

## 🏆 Project Stats

| Metric | Value |
|--------|-------|
| **Total Code Lines** | ~2,500+ |
| **Python Scripts** | 12 |
| **News Portals** | 7 |
| **URLs Collected** | 2,070+ |
| **Articles Analyzed** | 2,777 |
| **Time Period** | 2015-2025 (10 years) |
| **Visualizations** | 11 charts + word cloud |
| **Processing Time** | ~10 minutes (full pipeline) |

---

## 🎓 Citation

If you use this project or dataset in your research, please cite:

```
Whoosh News Analysis Project (2025)
Indonesian High-Speed Train Media Coverage Analysis
Dataset: 2,777 articles from 7 major Indonesian news portals (2015-2025)
```

---

**Last Updated:** October 31, 2025
**Project Status:** ✅ Complete
**Version:** 1.0.0

---

<div align="center">

**Built with ❤️ for Indonesian Infrastructure Research**

[Report Issue](https://github.com/emaranalytics/whoosh-news-portal-analysis/issues) • [GitHub](https://github.com/emaranalytics/whoosh-news-portal-analysis) • [Documentation](./ANALYSIS_SUMMARY.md)

</div>
