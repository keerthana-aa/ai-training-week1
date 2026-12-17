import json
import pytest
from fastapi.testclient import TestClient
import task2

client = TestClient(task2.app)


# Test 1: Successful LLM response
def test_success(monkeypatch):

    def mock_fake_llm(*args, **kwargs):
        return json.dumps({
            "score": 100,
            "matched_skills": ["python", "sql"],
            "missing_skills": [],
            "reasoning": "All skills matched"
        })

    monkeypatch.setattr(task2, "fake_llm", mock_fake_llm)

    response = client.post(
        "/analyze",
        data={
            "job_description": "Python SQL",
            "simulate": "none"
        },
        files={
            "resume": (
                "resume.txt",
                b"Python SQL developer",
                "text/plain"
            )
        }
    )

    assert response.status_code == 200
    assert response.json()["score"] == 100


# Test 2: Invalid JSON then success
def test_invalid_json_retry(monkeypatch):

    calls = {"count": 0}

    def mock_fake_llm(*args, **kwargs):

        calls["count"] += 1

        if calls["count"] == 1:
            return "Invalid JSON"

        return json.dumps({
            "score": 80,
            "matched_skills": ["python"],
            "missing_skills": ["sql"],
            "reasoning": "One skill matched"
        })

    monkeypatch.setattr(task2, "fake_llm", mock_fake_llm)
    monkeypatch.setattr(task2.time, "sleep", lambda x: None)

    response = client.post(
        "/analyze",
        data={
            "job_description": "Python SQL",
            "simulate": "none"
        },
        files={
            "resume": (
                "resume.txt",
                b"Python developer",
                "text/plain"
            )
        }
    )

    assert response.status_code == 200
    assert calls["count"] == 2


# Test 3: Empty file
def test_empty_file():

    response = client.post(
        "/analyze",
        data={
            "job_description": "Python Developer"
        },
        files={
            "resume": (
                "resume.txt",
                b"",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400


# Test 4: Wrong file type
def test_wrong_file_type():

    response = client.post(
        "/analyze",
        data={
            "job_description": "Python Developer"
        },
        files={
            "resume": (
                "resume.exe",
                b"wrong file",
                "application/octet-stream"
            )
        }
    )

    assert response.status_code == 400


# Test 5: Health check
def test_health():

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


# Test 6: LLM timeout and 503 response
def test_llm_timeout(monkeypatch):

    monkeypatch.setattr(
        task2.time,
        "sleep",
        lambda x: None
    )

    response = client.post(
        "/analyze",
        data={
            "job_description": "Python",
            "simulate": "timeout"
        },
        files={
            "resume": (
                "resume.txt",
                b"Python developer",
                "text/plain"
            )
        }
    )

    assert response.status_code == 503

