# Rule-based analyzer (no LLM call), so no API key is used. Key loading via .env is set up with load_dotenv().
import os
import re
import logging

import fitz
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="AI Resume Analyzer",
    description="Resume analysis based on job description",
    version="1.0"
)

# File and token limits
MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_TOKENS = 10000

SKILLS = [
    "python", "machine learning", "deep learning", "sql", "pandas",
    "numpy", "tensorflow", "pytorch", "fastapi", "nlp", "llm",
    "generative ai", "data analysis", "aws", "docker", "git"
]


def extract_resume_text(filename, content):
    extension = os.path.splitext(filename)[1].lower()

    if extension == ".txt":
        return content.decode("utf-8", errors="ignore")

    elif extension == ".pdf":
        try:
            document = fitz.open(stream=content, filetype="pdf")
            text = ""
            for page in document:
                text += page.get_text()
            document.close()
            return text
        except Exception:
            raise HTTPException(
                status_code=400,
                detail="Invalid or corrupted PDF file"
            )
    else:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are allowed"
        )


def find_skills(text):
    text = text.lower()
    found_skills = []
    for skill in SKILLS:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"
        if re.search(pattern, text):
            found_skills.append(skill)
    return found_skills


def analyze_resume(resume_text, job_description):
    resume_skills = find_skills(resume_text)
    job_skills = find_skills(job_description)

    matched_skills = [s for s in job_skills if s in resume_skills]
    missing_skills = [s for s in job_skills if s not in resume_skills]

    if job_skills:
        score = round(len(matched_skills) / len(job_skills) * 100, 2)
    else:
        score = 0

    reasoning = (
        f"Candidate matched {len(matched_skills)} "
        f"out of {len(job_skills)} required skills."
    )

    return {
        "candidate_name": "Extracted Resume",
        "score": score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "reasoning": reasoning
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Resume Analyzer API is running"
    }


@app.post("/analyze")
async def analyze(
    resume: UploadFile = File(...),
    job_description: str = Form(...)
):
    request_id = os.urandom(8).hex()
    logger.info("Request received: %s", request_id)

    # Validate file extension
    if not resume.filename.lower().endswith((".pdf", ".txt")):
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are allowed"
        )

    # Read uploaded file
    content = await resume.read()

    # Validate empty file
    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    # Validate file size
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds 5 MB limit"
        )

    # Validate job description
    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty"
        )

    # Extract resume text
    resume_text = extract_resume_text(resume.filename, content)

    if not resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No readable text found in resume"
        )

    # Approximate token limit check
    token_usage = len(resume_text.split()) + len(job_description.split())

    if token_usage > MAX_TOKENS:
        raise HTTPException(
            status_code=413,
            detail="Resume exceeds token limit"
        )

    # Analyze resume
    result = analyze_resume(resume_text, job_description)

    result["token_usage"] = token_usage
    result["estimated_cost"] = 0.0
    result["request_id"] = request_id

    logger.info("Request completed: %s", request_id)

    return result


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("task1:app", host="127.0.0.1", port=8000, reload=True)