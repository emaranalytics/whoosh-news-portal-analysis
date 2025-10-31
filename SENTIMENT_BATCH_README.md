# Gemini Batch Sentiment Analysis Workflow

This workflow uses Gemini Batch API to classify sentiment (positive, negative, neutral) for 4000 news URLs at 50% cost reduction.

## Setup

1. **Install required packages:**
   ```bash
   pip install google-genai pandas
   ```

2. **Set your Gemini API key:**
   ```bash
   export GEMINI_API_KEY="your-api-key-here"
   ```

   Or for Windows:
   ```cmd
   set GEMINI_API_KEY=your-api-key-here
   ```

## Workflow Steps

### Step 1: Create Batch Job
```bash
python 1_create_batch_job.py
```

**What it does:**
- Reads `news_portal/all_news_4000_random.csv`
- Extracts titles from URLs
- Creates a JSONL batch file with 4000 sentiment classification requests
- Uploads the file to Gemini API
- Creates a batch job using `gemini-2.0-flash-exp` model
- Saves job information to `batch_job_info.json` for monitoring

**Output:**
- `batch_input.jsonl` - Input file with all requests
- `batch_job_info.json` - Job metadata for monitoring

### Step 2: Monitor Batch Job
```bash
python 2_monitor_batch_job.py
```

**What it does:**
- Checks the current status of the batch job
- Displays progress statistics (succeeded, failed, pending)
- Offers continuous monitoring mode to auto-check every 60 seconds
- Updates job info when completed

**Job States:**
- `JOB_STATE_PENDING` - Waiting to start
- `JOB_STATE_RUNNING` - Processing
- `JOB_STATE_SUCCEEDED` - Completed successfully ✓
- `JOB_STATE_FAILED` - Failed ✗
- `JOB_STATE_CANCELLED` - Cancelled
- `JOB_STATE_EXPIRED` - Exceeded 48-hour limit

**Tip:** You can run this script multiple times to check progress.

### Step 3: Get Results
```bash
python 3_get_batch_results.py
```

**What it does:**
- Verifies job completed successfully
- Downloads the batch results JSONL file
- Parses sentiment from each response
- Merges sentiment into the original CSV
- Creates final output with sentiment column
- Displays sentiment distribution statistics

**Output:**
- `batch_output.jsonl` - Raw results from Gemini
- `news_portal/all_news_4000_with_sentiment.csv` - Final CSV with sentiment column
- `sentiment_analysis_summary.json` - Analysis summary

## Files Created

| File | Description |
|------|-------------|
| `batch_input.jsonl` | Input requests for batch API |
| `batch_output.jsonl` | Results from batch API |
| `batch_job_info.json` | Job tracking information |
| `sentiment_analysis_summary.json` | Final analysis summary |
| `news_portal/all_news_4000_with_sentiment.csv` | Final output with sentiment |

## Expected Timeline

- **Submission:** Immediate (Step 1)
- **Processing:** Typically completes within 24 hours, often faster
- **Retrieval:** Immediate once completed (Step 3)

## Sentiment Categories

- **positive** - Positive news/sentiment
- **negative** - Negative news/sentiment
- **neutral** - Neutral or ambiguous sentiment

## Cost

Using Gemini Batch API provides **50% cost reduction** compared to standard API calls.

For 4000 requests with `gemini-2.0-flash-exp`:
- Standard cost: ~$X
- Batch cost: ~$X/2 (50% discount)

## Troubleshooting

**Error: "GEMINI_API_KEY not set"**
- Make sure you exported the environment variable in your current terminal session

**Job stays in PENDING state**
- This is normal. Jobs can take up to 24 hours to process
- Use the continuous monitoring mode in Step 2 to track progress

**Some requests failed**
- Check `batch_output.jsonl` for error details
- Failed requests will default to 'neutral' sentiment
- Summary shows succeeded vs failed count

**Job EXPIRED**
- If the job takes more than 48 hours, it will expire
- You'll need to resubmit by running Step 1 again

## Notes

- The batch API processes requests asynchronously, so completion time may vary
- Results are stored for retrieval, so you can run Step 3 multiple times
- The model extracts sentiment from URL titles (cleaned from URL slugs)
- All intermediate files are saved for debugging and verification
