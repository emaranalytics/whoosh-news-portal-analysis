"""
Step 3: Get Batch Results and Merge with Original CSV
This script retrieves the batch job results and adds sentiment column to the CSV
"""
import json
import os
import pandas as pd
from datetime import datetime
from google import genai
import re

# Configuration
API_KEY = os.environ.get('GEMINI_API_KEY')
if not API_KEY:
    raise ValueError("Please set GEMINI_API_KEY environment variable")

# File paths
MONITORING_FILE = '/home/ridwan/App/python/Kuliah/Media Social Analysis/News Analysis/batch_job_info.json'
BATCH_OUTPUT_FILE = '/home/ridwan/App/python/Kuliah/Media Social Analysis/News Analysis/batch_output.jsonl'
OUTPUT_CSV = '/home/ridwan/App/python/Kuliah/Media Social Analysis/News Analysis/news_portal/all_news_4000_with_sentiment.csv'

# Load job information
if not os.path.exists(MONITORING_FILE):
    print(f"Error: Monitoring file not found: {MONITORING_FILE}")
    print("Please run 1_create_batch_job.py first")
    exit(1)

with open(MONITORING_FILE, 'r', encoding='utf-8') as f:
    job_info = json.load(f)

print(f"{'='*60}")
print(f"Retrieving Batch Results")
print(f"{'='*60}")
print(f"Job Name: {job_info['job_name']}")
print(f"{'='*60}\n")

# Create client
client = genai.Client(api_key=API_KEY)

# Get job status
print("Checking job status...")
batch_job = client.batches.get(name=job_info['job_name'])
state_str = str(batch_job.state)

print(f"Current State: {state_str}")

if 'SUCCEEDED' not in state_str:
    print(f"\nError: Job has not completed successfully yet")
    print(f"Current state: {state_str}")
    print("Please wait for the job to complete and run 2_monitor_batch_job.py to check status")
    exit(1)

# Get results from inline responses
print("\nRetrieving batch results...")

# Check if results are available as inline responses (note: results are in batch_job.dest)
if hasattr(batch_job.dest, 'inlined_responses') and batch_job.dest.inlined_responses:
    print(f"Found {len(batch_job.dest.inlined_responses)} inline responses")

    # Parse results
    print("\nParsing results...")
    results = {}
    succeeded_count = 0
    failed_count = 0

    for idx, response in enumerate(batch_job.dest.inlined_responses):
        # Extract sentiment from response
        sentiment = 'neutral'  # Default
        try:
            if hasattr(response, 'candidates') and response.candidates:
                response_text = response.candidates[0].content.parts[0].text.strip().lower()

                # Clean and extract sentiment
                response_text = re.sub(r'[^a-z]', '', response_text)

                if 'positive' in response_text:
                    sentiment = 'positive'
                elif 'negative' in response_text:
                    sentiment = 'negative'
                elif 'neutral' in response_text:
                    sentiment = 'neutral'

                succeeded_count += 1
            else:
                print(f"Warning: No candidates for request {idx}")
                failed_count += 1
        except (AttributeError, IndexError) as e:
            print(f"Warning: Could not parse response for request {idx}: {e}")
            failed_count += 1

        results[idx] = sentiment

    # Save results to JSONL for reference
    print(f"\nSaving results to: {BATCH_OUTPUT_FILE}")
    with open(BATCH_OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for idx, sentiment in results.items():
            f.write(json.dumps({'index': idx, 'sentiment': sentiment}, ensure_ascii=False) + '\n')

else:
    print("Error: No inline responses found in batch job")
    print("The batch job may still be processing or may have failed")
    exit(1)

print(f"Successfully parsed: {succeeded_count}")
print(f"Failed to parse: {failed_count}")

# Load original CSV
print(f"\nLoading original CSV: {job_info['csv_file']}")
df = pd.read_csv(job_info['csv_file'])
print(f"Original CSV rows: {len(df)}")

# Add sentiment column
print("\nAdding sentiment column...")
df['sentiment'] = df.index.map(lambda idx: results.get(idx, 'neutral'))

# Display sentiment distribution
print("\nSentiment Distribution:")
sentiment_counts = df['sentiment'].value_counts()
for sentiment, count in sentiment_counts.items():
    percentage = (count / len(df)) * 100
    print(f"  {sentiment.capitalize()}: {count} ({percentage:.1f}%)")

# Save to new CSV
print(f"\nSaving results to: {OUTPUT_CSV}")
df.to_csv(OUTPUT_CSV, index=False)

print(f"\n{'='*60}")
print("✓ Results successfully merged!")
print(f"{'='*60}")
print(f"Output file: {OUTPUT_CSV}")
print(f"Total rows: {len(df)}")
print(f"Columns: {df.columns.tolist()}")
print(f"{'='*60}")

# Display sample results
print("\nSample results (first 10 rows):")
print(df[['URL', 'sentiment']].head(10).to_string(index=False))

# Save summary
summary = {
    'job_name': job_info['job_name'],
    'total_rows': len(df),
    'sentiment_distribution': sentiment_counts.to_dict(),
    'succeeded': succeeded_count,
    'failed': failed_count,
    'output_csv': OUTPUT_CSV,
    'completed_at': datetime.now().isoformat()
}

summary_file = '/home/ridwan/App/python/Kuliah/Media Social Analysis/News Analysis/sentiment_analysis_summary.json'
with open(summary_file, 'w', encoding='utf-8') as f:
    json.dump(summary, f, indent=2, ensure_ascii=False)

print(f"\nSummary saved to: {summary_file}")
