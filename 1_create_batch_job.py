"""
Step 1: Create Gemini Batch Job for Sentiment Classification
This script reads the CSV, creates a JSONL batch file, and submits it to Gemini API
"""
import pandas as pd
import json
import os
from datetime import datetime
from google import genai

# Configuration
API_KEY = os.environ.get('GEMINI_API_KEY')  # Set your API key as environment variable
if not API_KEY:
    raise ValueError("Please set GEMINI_API_KEY environment variable")

# File paths
CSV_FILE = '/home/ridwan/App/python/Kuliah/Media Social Analysis/News Analysis/news_portal/all_news_4000_random.csv'
BATCH_INPUT_FILE = '/home/ridwan/App/python/Kuliah/Media Social Analysis/News Analysis/batch_input.jsonl'
MONITORING_FILE = '/home/ridwan/App/python/Kuliah/Media Social Analysis/News Analysis/batch_job_info.json'

# Read CSV
print("Reading CSV file...")
df = pd.read_csv(CSV_FILE)
print(f"Total rows: {len(df)}")
print(f"Columns: {df.columns.tolist()}")

# Extract titles from URLs (last part of URL after last /)
print("\nExtracting titles from URLs...")
df['title'] = df['URL'].apply(lambda x: x.split('/')[-1].replace('-', ' '))

# Create inline batch requests (for batches under 20MB)
print(f"\nCreating batch requests...")
inline_requests = []

for idx, row in df.iterrows():
    title = row['title']
    url = row['URL']

    # Create the sentiment classification prompt
    prompt = f"""Classify the sentiment of this news title into one of three categories: positive, negative, or neutral.

News title: "{title}"

Respond with ONLY one word: positive, negative, or neutral"""

    # Create batch request object (inline format - no custom_id wrapper)
    batch_request = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ],
                "role": "user"
            }
        ]
    }

    inline_requests.append(batch_request)

print(f"Created {len(inline_requests)} batch requests")

# Also save to JSONL file for reference (with index for tracking)
print(f"\nSaving batch requests to JSONL file: {BATCH_INPUT_FILE}")
with open(BATCH_INPUT_FILE, 'w', encoding='utf-8') as f:
    for idx, req in enumerate(inline_requests):
        # Add index for reference
        req_with_id = {'index': idx, **req}
        f.write(json.dumps(req_with_id, ensure_ascii=False) + '\n')

# Create client
print("\nInitializing Gemini client...")
client = genai.Client(api_key=API_KEY)

# Create batch job with inline requests
print("\nCreating batch job with inline requests...")
batch_job = client.batches.create(
    model='gemini-2.5-flash-lite',  # Using flash model for speed and cost
    src=inline_requests,
    config={
        'display_name': f'sentiment-classification-{datetime.now().strftime("%Y%m%d-%H%M%S")}'
    }
)

print(f"\n{'='*60}")
print(f"Batch job created successfully!")
print(f"Job Name: {batch_job.name}")
print(f"State: {batch_job.state}")
print(f"Create Time: {batch_job.create_time}")
print(f"{'='*60}")

# Save job information for monitoring
job_info = {
    'job_name': batch_job.name,
    'display_name': batch_job.display_name if hasattr(batch_job, 'display_name') else 'N/A',
    'state': str(batch_job.state),
    'create_time': str(batch_job.create_time),
    'csv_file': CSV_FILE,
    'total_requests': len(df),
    'batch_input_file': BATCH_INPUT_FILE,
    'created_at': datetime.now().isoformat(),
    'method': 'inline_requests'
}

with open(MONITORING_FILE, 'w', encoding='utf-8') as f:
    json.dump(job_info, f, indent=2, ensure_ascii=False)

print(f"\nJob information saved to: {MONITORING_FILE}")
print(f"\nNext steps:")
print(f"1. Run '2_monitor_batch_job.py' to check job status")
print(f"2. Once completed, run '3_get_batch_results.py' to retrieve and merge results")
