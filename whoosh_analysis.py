"""
Comprehensive Analysis of 'Whoosh' News Articles
Analyzes all scraped news data and generates visualizations
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
from collections import Counter
import re
from wordcloud import WordCloud
import warnings
warnings.filterwarnings('ignore')

# Set style for better visualizations
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

def load_all_results(filepath='news_portal/news_results_final.csv'):
    """Load the final results CSV"""
    print("Loading news data...")
    df = pd.read_csv(filepath)
    print(f"Loaded {len(df)} articles")
    return df

def clean_and_prepare_data(df):
    """Clean and prepare data for analysis"""
    print("\nCleaning and preparing data...")

    # Filter only successful scrapes
    df_success = df[df['status'] == 'success'].copy()
    print(f"Successful articles: {len(df_success)} ({len(df_success)/len(df)*100:.2f}%)")

    # Convert publish_date to datetime
    df_success['publish_date'] = pd.to_datetime(df_success['publish_date'], errors='coerce')

    # Extract domain from URL
    df_success['domain'] = df_success['url'].apply(lambda x: re.findall(r'https?://(?:www\.)?([^/]+)', x)[0] if pd.notna(x) else '')

    # Calculate text length
    df_success['text_length'] = df_success['text'].apply(lambda x: len(str(x)) if pd.notna(x) else 0)
    df_success['summary_length'] = df_success['summary'].apply(lambda x: len(str(x)) if pd.notna(x) else 0)

    # Extract year and month
    df_success['year'] = df_success['publish_date'].dt.year
    df_success['month'] = df_success['publish_date'].dt.month
    df_success['year_month'] = df_success['publish_date'].dt.to_period('M')

    return df_success

def analyze_basic_statistics(df):
    """Generate basic statistics"""
    print("\n" + "="*60)
    print("BASIC STATISTICS")
    print("="*60)

    stats = {
        'Total Articles': len(df),
        'Unique Domains': df['domain'].nunique(),
        'Date Range': f"{df['publish_date'].min()} to {df['publish_date'].max()}",
        'Avg Text Length': f"{df['text_length'].mean():.0f} characters",
        'Avg Summary Length': f"{df['summary_length'].mean():.0f} characters",
        'Articles with Keywords': df['keywords'].notna().sum(),
        'Articles with Images': df['top_image'].notna().sum()
    }

    for key, value in stats.items():
        print(f"{key:.<40} {value}")

    return stats

def analyze_domains(df):
    """Analyze top news domains"""
    print("\n" + "="*60)
    print("TOP 10 NEWS SOURCES")
    print("="*60)

    domain_counts = df['domain'].value_counts().head(10)
    for domain, count in domain_counts.items():
        print(f"{domain:.<40} {count:>5} articles")

    return domain_counts

def analyze_temporal_trends(df):
    """Analyze temporal trends"""
    print("\n" + "="*60)
    print("TEMPORAL ANALYSIS")
    print("="*60)

    # Articles by year
    yearly = df['year'].value_counts().sort_index()
    print("\nArticles by Year:")
    for year, count in yearly.items():
        if pd.notna(year):
            print(f"  {int(year):.<40} {count:>5} articles")

    # Articles by month (recent year)
    if len(df[df['year'] == 2025]) > 0:
        monthly_2025 = df[df['year'] == 2025]['month'].value_counts().sort_index()
        print("\nArticles in 2025 by Month:")
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        for month, count in monthly_2025.items():
            if pd.notna(month):
                print(f"  {month_names[int(month)-1]:.<40} {count:>5} articles")

    return yearly

def extract_keywords_analysis(df):
    """Analyze most common keywords"""
    print("\n" + "="*60)
    print("KEYWORD ANALYSIS")
    print("="*60)

    # Collect all keywords
    all_keywords = []
    for keywords in df['keywords'].dropna():
        if isinstance(keywords, str) and keywords:
            all_keywords.extend([k.strip().lower() for k in keywords.split(',')])

    # Count keywords
    keyword_counter = Counter(all_keywords)
    top_keywords = keyword_counter.most_common(20)

    print("\nTop 20 Keywords:")
    for keyword, count in top_keywords:
        print(f"{keyword:.<40} {count:>5} mentions")

    return top_keywords

def analyze_sentiment_topics(df):
    """Analyze topics and themes in titles"""
    print("\n" + "="*60)
    print("TOPIC ANALYSIS FROM TITLES")
    print("="*60)

    # Keywords to search in titles
    topics = {
        'KPK/Corruption': ['kpk', 'korupsi', 'markup', 'dugaan'],
        'Ticket/Pricing': ['tiket', 'harga', 'diskon', 'promo'],
        'Operations': ['penumpang', 'operasional', 'perjalanan', 'trip'],
        'Infrastructure': ['infrastruktur', 'stasiun', 'jalur', 'rute'],
        'Government/Politics': ['jokowi', 'prabowo', 'menteri', 'pemerintah'],
        'Finance/Investment': ['investasi', 'utang', 'biaya', 'laba'],
        'Issues/Problems': ['masalah', 'gangguan', 'insiden', 'kecelakaan', 'viral']
    }

    topic_counts = {}
    for topic, keywords in topics.items():
        count = 0
        for title in df['title'].dropna():
            if any(keyword in str(title).lower() for keyword in keywords):
                count += 1
        topic_counts[topic] = count

    print("\nArticles by Topic:")
    for topic, count in sorted(topic_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"{topic:.<40} {count:>5} articles")

    return topic_counts

def create_visualizations(df, domain_counts, yearly, topic_counts, top_keywords):
    """Create comprehensive visualizations"""
    print("\n" + "="*60)
    print("GENERATING VISUALIZATIONS")
    print("="*60)

    # Create figure with subplots
    fig = plt.figure(figsize=(20, 12))

    # 1. Top 10 News Sources
    ax1 = plt.subplot(3, 3, 1)
    domain_counts.plot(kind='barh', ax=ax1, color='steelblue')
    ax1.set_xlabel('Number of Articles')
    ax1.set_title('Top 10 News Sources', fontsize=12, fontweight='bold')
    ax1.invert_yaxis()

    # 2. Articles by Year
    ax2 = plt.subplot(3, 3, 2)
    yearly_clean = yearly[yearly.index.notna()].sort_index()
    ax2.bar(yearly_clean.index.astype(int), yearly_clean.values, color='coral')
    ax2.set_xlabel('Year')
    ax2.set_ylabel('Number of Articles')
    ax2.set_title('Articles by Year', fontsize=12, fontweight='bold')
    ax2.grid(axis='y', alpha=0.3)

    # 3. Text Length Distribution
    ax3 = plt.subplot(3, 3, 3)
    df['text_length'].hist(bins=50, ax=ax3, color='green', alpha=0.7, edgecolor='black')
    ax3.set_xlabel('Text Length (characters)')
    ax3.set_ylabel('Frequency')
    ax3.set_title('Article Text Length Distribution', fontsize=12, fontweight='bold')
    ax3.axvline(df['text_length'].mean(), color='red', linestyle='--', label=f'Mean: {df["text_length"].mean():.0f}')
    ax3.legend()

    # 4. Topic Distribution
    ax4 = plt.subplot(3, 3, 4)
    topics_df = pd.Series(topic_counts).sort_values(ascending=True)
    topics_df.plot(kind='barh', ax=ax4, color='purple')
    ax4.set_xlabel('Number of Articles')
    ax4.set_title('Articles by Topic', fontsize=12, fontweight='bold')

    # 5. Timeline of Articles
    ax5 = plt.subplot(3, 3, 5)
    df_timeline = df[df['publish_date'].notna()].copy()
    df_timeline['date_only'] = df_timeline['publish_date'].dt.date
    timeline_counts = df_timeline.groupby('date_only').size()
    ax5.plot(timeline_counts.index, timeline_counts.values, linewidth=2, color='darkblue')
    ax5.fill_between(timeline_counts.index, timeline_counts.values, alpha=0.3)
    ax5.set_xlabel('Date')
    ax5.set_ylabel('Number of Articles')
    ax5.set_title('Article Publication Timeline', fontsize=12, fontweight='bold')
    ax5.grid(alpha=0.3)
    plt.setp(ax5.xaxis.get_majorticklabels(), rotation=45, ha='right')

    # 6. Top 15 Keywords
    ax6 = plt.subplot(3, 3, 6)
    keywords_df = pd.DataFrame(top_keywords[:15], columns=['Keyword', 'Count'])
    ax6.barh(keywords_df['Keyword'], keywords_df['Count'], color='teal')
    ax6.set_xlabel('Frequency')
    ax6.set_title('Top 15 Keywords', fontsize=12, fontweight='bold')
    ax6.invert_yaxis()

    # 7. Articles with/without Images
    ax7 = plt.subplot(3, 3, 7)
    image_data = [df['top_image'].notna().sum(), df['top_image'].isna().sum()]
    ax7.pie(image_data, labels=['With Image', 'Without Image'], autopct='%1.1f%%',
            colors=['lightgreen', 'lightcoral'], startangle=90)
    ax7.set_title('Articles with/without Images', fontsize=12, fontweight='bold')

    # 8. Summary vs Text Length
    ax8 = plt.subplot(3, 3, 8)
    sample_df = df.sample(min(1000, len(df)))
    ax8.scatter(sample_df['text_length'], sample_df['summary_length'], alpha=0.3, color='orange')
    ax8.set_xlabel('Text Length')
    ax8.set_ylabel('Summary Length')
    ax8.set_title('Text vs Summary Length', fontsize=12, fontweight='bold')
    ax8.grid(alpha=0.3)

    # 9. Monthly trend for 2025
    ax9 = plt.subplot(3, 3, 9)
    if len(df[df['year'] == 2025]) > 0:
        monthly_2025 = df[df['year'] == 2025]['month'].value_counts().sort_index()
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        labels = [month_names[int(m)-1] for m in monthly_2025.index if pd.notna(m)]
        ax9.bar(labels, monthly_2025.values, color='skyblue')
        ax9.set_xlabel('Month')
        ax9.set_ylabel('Number of Articles')
        ax9.set_title('Articles in 2025 by Month', fontsize=12, fontweight='bold')
        ax9.grid(axis='y', alpha=0.3)
        plt.setp(ax9.xaxis.get_majorticklabels(), rotation=45, ha='right')
    else:
        ax9.text(0.5, 0.5, 'No 2025 data available', ha='center', va='center', transform=ax9.transAxes)
        ax9.set_title('Articles in 2025 by Month', fontsize=12, fontweight='bold')

    plt.tight_layout()
    plt.savefig('analysis_results/whoosh_analysis_comprehensive.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: analysis_results/whoosh_analysis_comprehensive.png")

    # Create WordCloud
    create_wordcloud(df)

def create_wordcloud(df):
    """Create word cloud from article text"""
    print("\nGenerating word cloud...")

    # Combine all text
    all_text = ' '.join(df['text'].dropna().astype(str))

    # Indonesian stopwords
    indonesian_stopwords = set([
        'yang', 'dan', 'di', 'ke', 'dari', 'untuk', 'dengan', 'pada', 'adalah',
        'ini', 'itu', 'tidak', 'atau', 'dalam', 'akan', 'juga', 'ada', 'oleh',
        'telah', 'sudah', 'dapat', 'saat', 'serta', 'antara', 'namun', 'kali',
        'hingga', 'karena', 'tersebut', 'kata', 'masih', 'setelah', 'bisa',
        'hanya', 'lebih', 'saja', 'kami', 'anda', 'mereka', 'para', 'seperti',
        'bahwa', 'menjadi', 'memiliki', 'sekitar', 'harus', 'pun', 'banyak'
    ])

    # Create word cloud
    wordcloud = WordCloud(
        width=1600,
        height=800,
        background_color='white',
        stopwords=indonesian_stopwords,
        max_words=100,
        colormap='viridis',
        relative_scaling=0.5,
        min_font_size=10
    ).generate(all_text)

    # Plot
    plt.figure(figsize=(20, 10))
    plt.imshow(wordcloud, interpolation='bilinear')
    plt.axis('off')
    plt.title('Whoosh News Articles - Word Cloud', fontsize=20, fontweight='bold', pad=20)
    plt.tight_layout(pad=0)
    plt.savefig('analysis_results/whoosh_wordcloud.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: analysis_results/whoosh_wordcloud.png")
    plt.close()

def create_detailed_report(df, stats, domain_counts, topic_counts, top_keywords):
    """Create detailed text report"""
    print("\n" + "="*60)
    print("GENERATING DETAILED REPORT")
    print("="*60)

    report = []
    report.append("="*70)
    report.append("COMPREHENSIVE ANALYSIS OF WHOOSH NEWS ARTICLES")
    report.append("="*70)
    report.append(f"\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"\nDataset: {len(df)} articles")

    report.append("\n\n" + "="*70)
    report.append("1. OVERVIEW")
    report.append("="*70)
    for key, value in stats.items():
        report.append(f"  • {key}: {value}")

    report.append("\n\n" + "="*70)
    report.append("2. TOP NEWS SOURCES")
    report.append("="*70)
    for i, (domain, count) in enumerate(domain_counts.items(), 1):
        pct = (count / len(df)) * 100
        report.append(f"  {i:2d}. {domain:40s} - {count:4d} articles ({pct:5.2f}%)")

    report.append("\n\n" + "="*70)
    report.append("3. TOPIC DISTRIBUTION")
    report.append("="*70)
    for topic, count in sorted(topic_counts.items(), key=lambda x: x[1], reverse=True):
        pct = (count / len(df)) * 100
        report.append(f"  • {topic:40s} - {count:4d} articles ({pct:5.2f}%)")

    report.append("\n\n" + "="*70)
    report.append("4. TOP KEYWORDS")
    report.append("="*70)
    for i, (keyword, count) in enumerate(top_keywords, 1):
        report.append(f"  {i:2d}. {keyword:40s} - {count:4d} mentions")

    report.append("\n\n" + "="*70)
    report.append("5. CONTENT CHARACTERISTICS")
    report.append("="*70)
    report.append(f"  • Average Article Length: {df['text_length'].mean():.0f} characters")
    report.append(f"  • Median Article Length: {df['text_length'].median():.0f} characters")
    report.append(f"  • Shortest Article: {df['text_length'].min():.0f} characters")
    report.append(f"  • Longest Article: {df['text_length'].max():.0f} characters")
    report.append(f"  • Average Summary Length: {df['summary_length'].mean():.0f} characters")
    report.append(f"  • Articles with Images: {df['top_image'].notna().sum()} ({df['top_image'].notna().sum()/len(df)*100:.2f}%)")

    report.append("\n\n" + "="*70)
    report.append("6. SAMPLE ARTICLE TITLES")
    report.append("="*70)
    sample_titles = df.sample(min(10, len(df)))['title'].tolist()
    for i, title in enumerate(sample_titles, 1):
        report.append(f"  {i:2d}. {title}")

    report.append("\n\n" + "="*70)
    report.append("7. KEY INSIGHTS")
    report.append("="*70)

    # Generate insights
    top_domain = domain_counts.index[0]
    top_topic = max(topic_counts.items(), key=lambda x: x[1])[0]

    report.append(f"  • Most Active News Source: {top_domain} with {domain_counts[top_domain]} articles")
    report.append(f"  • Most Covered Topic: {top_topic} with {topic_counts[top_topic]} articles")
    report.append(f"  • Coverage Period: {df['publish_date'].min().strftime('%Y-%m-%d')} to {df['publish_date'].max().strftime('%Y-%m-%d')}")

    if 'KPK/Corruption' in topic_counts:
        report.append(f"  • Corruption/KPK Related: {topic_counts['KPK/Corruption']} articles ({topic_counts['KPK/Corruption']/len(df)*100:.2f}%)")

    recent_articles = len(df[df['year'] == 2025])
    if recent_articles > 0:
        report.append(f"  • Recent Coverage (2025): {recent_articles} articles")

    report.append("\n" + "="*70)
    report.append("END OF REPORT")
    report.append("="*70)

    # Save report
    report_text = '\n'.join(report)
    with open('analysis_results/whoosh_analysis_report.txt', 'w', encoding='utf-8') as f:
        f.write(report_text)

    print("✓ Saved: analysis_results/whoosh_analysis_report.txt")

    return report_text

def main():
    """Main analysis function"""
    print("\n" + "="*70)
    print("WHOOSH NEWS ANALYSIS - COMPREHENSIVE REPORT")
    print("="*70)

    # Load data
    df = load_all_results()

    # Clean and prepare
    df_clean = clean_and_prepare_data(df)

    # Perform analyses
    stats = analyze_basic_statistics(df_clean)
    domain_counts = analyze_domains(df_clean)
    yearly = analyze_temporal_trends(df_clean)
    top_keywords = extract_keywords_analysis(df_clean)
    topic_counts = analyze_sentiment_topics(df_clean)

    # Create visualizations
    create_visualizations(df_clean, domain_counts, yearly, topic_counts, top_keywords)

    # Create report
    report = create_detailed_report(df_clean, stats, domain_counts, topic_counts, top_keywords)

    print("\n" + "="*70)
    print("ANALYSIS COMPLETE!")
    print("="*70)
    print("\nGenerated files:")
    print("  1. analysis_results/whoosh_analysis_comprehensive.png - Main visualization")
    print("  2. analysis_results/whoosh_wordcloud.png - Word cloud")
    print("  3. analysis_results/whoosh_analysis_report.txt - Detailed text report")
    print("\n" + "="*70)

if __name__ == "__main__":
    main()
