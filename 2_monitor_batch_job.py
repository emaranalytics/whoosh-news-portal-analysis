"""
Step 2: Monitor Gemini Batch Job Status
This script checks the status of the batch job and displays progress
"""
import json
import os
import time
from datetime import datetime
from google import genai

# Configuration
API_KEY = os.environ.get('GEMINI_API_KEY')
if not API_KEY:
    raise ValueError("Please set GEMINI_API_KEY environment variable")

# File paths
MONITORING_FILE = '/home/ridwan/App/python/Kuliah/Media Social Analysis/News Analysis/batch_job_info.json'

# Load job information
if not os.path.exists(MONITORING_FILE):
    print(f"Error: Monitoring file not found: {MONITORING_FILE}")
    print("Please run 1_create_batch_job.py first")
    exit(1)

with open(MONITORING_FILE, 'r', encoding='utf-8') as f:
    job_info = json.load(f)

print(f"{'='*60}")
print(f"Monitoring Batch Job")
print(f"{'='*60}")
print(f"Job Name: {job_info['job_name']}")
print(f"Display Name: {job_info['display_name']}")
print(f"Created: {job_info['created_at']}")
print(f"Total Requests: {job_info['total_requests']}")
print(f"{'='*60}\n")

# Create client
client = genai.Client(api_key=API_KEY)

# Get job status
print("Fetching current job status...\n")
batch_job = client.batches.get(name=job_info['job_name'])

# Display status
print(f"Current State: {batch_job.state}")
print(f"Create Time: {batch_job.create_time}")
print(f"Update Time: {batch_job.update_time}")

# Display statistics if available
if hasattr(batch_job, 'request_counts') and batch_job.request_counts:
    print(f"\nRequest Statistics:")
    counts = batch_job.request_counts
    if hasattr(counts, 'total'):
        print(f"  Total: {counts.total}")
    if hasattr(counts, 'succeeded'):
        print(f"  Succeeded: {counts.succeeded}")
    if hasattr(counts, 'failed'):
        print(f"  Failed: {counts.failed}")
    if hasattr(counts, 'pending'):
        print(f"  Pending: {counts.pending}")
    if hasattr(counts, 'running'):
        print(f"  Running: {counts.running}")

# Check completion
state_str = str(batch_job.state)
if 'SUCCEEDED' in state_str:
    print(f"\n{'='*60}")
    print("✓ Job completed successfully!")
    print("Run '3_get_batch_results.py' to retrieve and merge results")
    print(f"{'='*60}")

    # Update monitoring file with completion info
    job_info['state'] = state_str
    job_info['completed_at'] = datetime.now().isoformat()
    job_info['update_time'] = str(batch_job.update_time)

    with open(MONITORING_FILE, 'w', encoding='utf-8') as f:
        json.dump(job_info, f, indent=2, ensure_ascii=False)

elif 'FAILED' in state_str:
    print(f"\n{'='*60}")
    print("✗ Job failed!")
    if hasattr(batch_job, 'error'):
        print(f"Error: {batch_job.error}")
    print(f"{'='*60}")

elif 'RUNNING' in state_str or 'PENDING' in state_str:
    print(f"\n{'='*60}")
    print("⏳ Job is still processing...")
    print("Run this script again later to check status")
    print(f"{'='*60}")

elif 'CANCELLED' in state_str:
    print(f"\n{'='*60}")
    print("✗ Job was cancelled")
    print(f"{'='*60}")

elif 'EXPIRED' in state_str:
    print(f"\n{'='*60}")
    print("✗ Job expired (exceeded 48-hour limit)")
    print(f"{'='*60}")

# Optional: Continuous monitoring mode
print("\n" + "="*60)
monitor_continuously = input("Do you want to continuously monitor until completion? (y/n): ").lower().strip()

if monitor_continuously == 'y':
    print("\nMonitoring job... (Press Ctrl+C to stop)")
    check_interval = 60  # Check every 60 seconds

    try:
        while True:
            batch_job = client.batches.get(name=job_info['job_name'])
            state_str = str(batch_job.state)

            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{timestamp}] State: {state_str}", end="")

            if hasattr(batch_job, 'request_counts') and batch_job.request_counts:
                counts = batch_job.request_counts
                if hasattr(counts, 'succeeded') and hasattr(counts, 'total'):
                    print(f" | Progress: {counts.succeeded}/{counts.total}", end="")

            print()  # New line

            if 'SUCCEEDED' in state_str or 'FAILED' in state_str or 'CANCELLED' in state_str or 'EXPIRED' in state_str:
                print(f"\nJob finished with state: {state_str}")
                break

            time.sleep(check_interval)

    except KeyboardInterrupt:
        print("\n\nMonitoring stopped by user")
