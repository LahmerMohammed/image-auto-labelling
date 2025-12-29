# Backend API (async jobs)

Base URL prefix: `/api`

## Flow summary
1) Create a job and upload images.  
2) Trigger the job to run.  
3) Poll job status; when `status=completed`, the same status endpoint streams the CSV file.  
4) You can cancel before it starts running.

## Endpoints

### 1) Create job + upload images
- `POST /api/jobs`
- Content-Type: `multipart/form-data`
- Fields:
  - `files`: one or more image files (required)
  - `callback_url`: optional URL to receive a webhook on completion/failure
- Response `201`:
```json
{
  "job_id": "string",
  "status": "created",
  "uploaded": 2,
  "errors": []
}
```
- Errors: `400` on missing files or no valid images.

### 2) Run job
- `POST /api/jobs/{job_id}/run`
- Response `200`:
```json
{ "job_id": "string", "status": "queued" }
```
- Errors: `404` if not found; `400` if already running/finished/canceled.

### 3) Cancel job
- `POST /api/jobs/{job_id}/cancel`
- Response `200`:
```json
{ "job_id": "string", "status": "canceled", "error": "Canceled by user." }
```
- Errors: `404` if not found; `400` if already running/finished.

### 4) Get job status (and download results)
- `GET /api/jobs/{job_id}`
- If job is **running/queued/created**:
```json
{ "job_id": "string", "status": "running" }
```
- If job **failed or canceled**:
```json
{ "job_id": "string", "status": "failed", "error": "reason" }
```
- If job **completed**: returns the CSV file directly as `text/csv` with a download filename.
  - Frontend: issue a GET and download the response body; no JSON payload on success.
  - If the CSV is missing unexpectedly, response is `404` with JSON `{ "error": "Results not available." }`.

## Webhooks (optional)
- If `callback_url` is provided, the backend POSTs on completion/failure (best-effort, 5s timeout). Payload:
```json
{
  "job_id": "string",
  "status": "completed" | "failed" | "canceled",
  "result_url": "/api/jobs/{job_id}/results",  // legacy field; status endpoint now serves CSV directly
  "error": null | "reason"
}
```
- The worker does not retry on webhook failure; errors are logged.

## Notes
- Supported image types: .jpg, .jpeg, .png, .webp
- Max content length is controlled by Flask `MAX_CONTENT_LENGTH` (see app config).
- Inference currently uses the local Ollama model `gemma3:12b`.

## Run locally
1) From the `backend/` directory, ensure the dev script is executable:  
   `chmod +x dev_setup.sh`
2) Start the server (creates venv, installs deps, runs Flask):  
   `./dev_setup.sh`
3) API base: `http://localhost:5000/api`
4) To stop: `Ctrl+C`
