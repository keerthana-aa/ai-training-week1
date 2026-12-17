# AI Resume Analyzer

## Purpose
FastAPI service that takes a resume (PDF/TXT) and a job description, extracts skills, and returns a match score with matched/missing skills and reasoning.

## Architecture
Client -> FastAPI `/analyze` -> validation (type, size, empty, token limit) -> text extraction (PyMuPDF) -> LLM call (simulated) with timeout + 3 retries -> JSON result (score, matched_skills, missing_skills, reasoning, token_usage, estimated_cost, request_id)

Other endpoints: `GET /health`, `GET /docs`

## Setup
```
python -m venv .venv
.venv\Scripts\activate
pip install fastapi uvicorn python-dotenv pymupdf python-multipart pytest httpx pytest-cov
copy .env.example .env
```

## Run
```
python -m uvicorn task1:app --reload
```
Open http://127.0.0.1:8000/docs

## Example curl
```
curl -X POST http://127.0.0.1:8000/analyze -F "resume=@resume1.txt" -F "job_description=Python, SQL, Machine Learning"
```

## Tests
```
python -m pytest test_task1.py -v
python -m pytest test_task1.py --cov=task1
python evaluate.py
```

## Error handling
| Case | Status |
|---|---|
| Wrong file type / empty file / empty job description | 400 |
| File over 5 MB / resume over token limit | 413 |
| LLM invalid JSON | 502 |
| LLM timeout / rate limit | 503 |

## Limitations
- The LLM is simulated; scoring is keyword based, not real understanding.
- Only a fixed list of 16 skills is detected.
- Scanned (image) PDFs have no readable text.
- Token count is approximate (word count).

## Fairness note
Automated scoring can be biased or miss skills written differently. Results are a screening aid only. A human must review every decision, and no candidate should be rejected by the score alone.
