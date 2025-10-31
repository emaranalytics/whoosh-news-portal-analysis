# Gemini Batch API Documentation

## Overview

The Gemini Batch API processes large request volumes asynchronously at **50% of the standard cost** with a typical 24-hour turnaround, though many jobs complete faster. It's designed for non-urgent tasks like data preprocessing and evaluations.

## Submission Methods

### 1. Inline Requests
For smaller batches under 20MB, embed `GenerateContentRequest` objects directly in your batch creation request. Returns a list of `inlineResponse` objects.

### 2. Input File Method
For larger requests, prepare a JSON Lines (JSONL) file with each line containing a complete request and user-defined key. Upload via the File API (2GB maximum per file). Returns a JSONL file with responses or status objects.

## Key Code Examples

### Python - Inline Requests:
```python
inline_batch_job = client.batches.create(
    model="models/gemini-2.5-flash",
    src=inline_requests,
    config={'display_name': "job-name"}
)
```

### JavaScript - File Upload:
```javascript
const fileBatchJob = await ai.batches.create({
    model: 'gemini-2.5-flash',
    src: uploadedFile.name,
    config: {displayName: 'file-upload-job'}
});
```

## Job Status Monitoring

Batch jobs progress through these states:
- `JOB_STATE_PENDING`: Waiting for processing
- `JOB_STATE_RUNNING`: In progress
- `JOB_STATE_SUCCEEDED`: Complete, results available
- `JOB_STATE_FAILED`: Failed—check error details
- `JOB_STATE_CANCELLED`: User-canceled
- `JOB_STATE_EXPIRED`: Exceeded 48-hour limit

Poll status periodically using the job name until completion.

## Retrieving Results

Once `JOB_STATE_SUCCEEDED`, access results via:
- **File output**: Download using the returned filename
- **Inline output**: Access `batch_job.dest.inlined_responses`

For embeddings, check `inlined_embed_content_responses`.

## Advanced Features

- **Structured output support**: Specify `response_schema` in request config
- **System instructions & tools**: Include per-request in config
- **Embeddings batches**: Use `batches.create_embeddings()` API
- **Context caching**: Enabled for batch requests with standard pricing for cache hits

## Job Management

### Cancel Job:
```python
client.batches.cancel(name=batch_job.name)
```

### Delete Job:
```python
client.batches.delete(name=batch_job.name)
```

## Best Practices

1. Use file input for large requests (over 20MB)
2. Check `batchStats` for failure counts
3. Avoid duplicate submissions
4. Break extremely large batches into smaller ones for faster intermediate results
5. Poll status periodically (don't poll too frequently)
6. Save job name for monitoring and result retrieval

## JSONL File Format for Input

Each line should be a complete JSON object with:
- `custom_id`: Your unique identifier for the request
- `request`: The complete GenerateContentRequest object

Example:
```json
{"custom_id": "request-1", "request": {"contents": [{"parts": [{"text": "Classify sentiment..."}]}]}}
{"custom_id": "request-2", "request": {"contents": [{"parts": [{"text": "Classify sentiment..."}]}]}}
```

## Output Format

The output JSONL file will contain:
- `custom_id`: Your original identifier
- `response`: The API response
- `status`: Request status (success or error)
