import asyncio
import json
from pathlib import Path
from types import SimpleNamespace

import pymupdf
import pytest

from job_finder_mcp.config.settings import settings
from job_finder_mcp.models.resume import ResumeProfile
from job_finder_mcp.services.job_api import JobAPI, clear_job_cache, normalize_job
from job_finder_mcp.services.llm_analyzer import analyze_resume_text
from job_finder_mcp.services.pdf_parser import extract_text_from_pdf
from job_finder_mcp.tools import recommend_jobs


def _create_pdf(path: Path, text: str) -> Path:
    doc = pymupdf.open()
    page = doc.new_page()
    if text:
        page.insert_text((72, 72), text)
    doc.save(path)
    doc.close()
    return path


class _FakeOpenAIClient:
    def __init__(self, payload: dict) -> None:
        self.payload = payload
        self.calls: list[dict] = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **kwargs):
        self.calls.append(kwargs)
        message = SimpleNamespace(content=json.dumps(self.payload))
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


class _FakeApifyClient:
    def __init__(self, items: list[dict]) -> None:
        self.items = items

    def actor(self, _actor_id: str):
        return SimpleNamespace(
            call=lambda **_kwargs: SimpleNamespace(default_dataset_id="ds-123")
        )

    def dataset(self, _dataset_id: str):
        return SimpleNamespace(
            list_items=lambda limit=20: SimpleNamespace(items=self.items[:limit])
        )


def test_extract_text_from_pdf(tmp_path: Path) -> None:
    pdf_path = _create_pdf(
        tmp_path / "resume.pdf",
        "Arjun Manoj\nPython Developer\nSkills: Python, FastAPI, React",
    )

    text = extract_text_from_pdf(str(pdf_path))

    assert "Arjun Manoj" in text
    assert "Python Developer" in text
    assert "FastAPI" in text


def test_extract_text_from_pdf_errors(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        extract_text_from_pdf(str(tmp_path / "missing.pdf"))

    txt_file = tmp_path / "notes.txt"
    txt_file.write_text("hello", encoding="utf-8")
    with pytest.raises(ValueError, match=r"\.pdf"):
        extract_text_from_pdf(str(txt_file))

    blank_pdf = _create_pdf(tmp_path / "blank.pdf", "")
    with pytest.raises(ValueError, match="No readable text"):
        extract_text_from_pdf(str(blank_pdf))


def test_resume_profile_to_search_filters_deduplicates() -> None:
    profile = ResumeProfile(
        target_roles=["Frontend Developer", "React Engineer"],
        skills=["React", "TypeScript", "Python"],
        preferred_location="Remote",
        remote_preferred=True,
        search_keywords=["react", "Next.js", "TypeScript"],
    )

    assert profile.to_search_filters() == {
        "query": "Frontend Developer",
        "location": "Remote",
        "remote": True,
        "keywords": ["react", "Next.js", "TypeScript", "Python"],
    }


def test_analyze_resume_text_with_fake_llm() -> None:
    fake_client = _FakeOpenAIClient(
        {
            "summary": "Full-stack developer focused on Python and React.",
            "target_roles": ["Python Developer", "Full-Stack Engineer"],
            "skills": ["Python", "React", "MCP"],
            "experience_years": 3,
            "preferred_location": "Remote",
            "remote_preferred": True,
            "search_keywords": ["Python", "FastAPI", "React"],
        }
    )

    profile = analyze_resume_text(
        "Experienced Python and React developer seeking remote roles.",
        client=fake_client,
    )

    assert profile.target_roles[0] == "Python Developer"
    assert profile.experience_years == 3
    assert profile.remote_preferred is True
    assert fake_client.calls[0]["model"] == settings.openai_model
    assert fake_client.calls[0]["response_format"] == {"type": "json_object"}


def test_normalize_job_maps_common_apify_fields() -> None:
    job = normalize_job(
        {
            "jobId": "abc-1",
            "positionName": "Senior React Engineer",
            "companyName": "Acme Corp",
            "formattedLocation": "Remote - India",
            "descriptionText": "Build React and TypeScript apps.",
            "applyUrl": "https://example.com/jobs/abc-1",
        }
    )

    assert job.id == "abc-1"
    assert job.title == "Senior React Engineer"
    assert job.company == "Acme Corp"
    assert job.location == "Remote - India"
    assert job.remote is True
    assert job.url == "https://example.com/jobs/abc-1"


def test_job_api_search_and_cached_details() -> None:
    clear_job_cache()
    fake_apify = _FakeApifyClient(
        [
            {
                "id": "job-42",
                "title": "Python Backend Developer",
                "company": "Example Inc",
                "location": "Remote",
                "description": "Python, FastAPI, PostgreSQL",
                "url": "https://example.com/jobs/42",
                "remote": True,
            }
        ]
    )

    api = JobAPI(client=fake_apify)

    results = asyncio.run(api.search(query="Python Developer", location="Remote"))
    assert len(results) == 1
    assert results[0]["id"] == "job-42"

    assert asyncio.run(api.get_details("job-42"))["title"] == "Python Backend Developer"
    assert asyncio.run(api.get_details("https://example.com/jobs/42"))["company"] == "Example Inc"


def test_job_api_unconfigured_returns_empty(monkeypatch: pytest.MonkeyPatch) -> None:
    clear_job_cache()
    monkeypatch.setattr(
        "job_finder_mcp.services.job_api.settings",
        SimpleNamespace(apify_token="", apify_actor_id=""),
    )
    api = JobAPI()

    assert api.is_configured is False
    assert asyncio.run(api.search("Python")) == []
    assert asyncio.run(api.get_details("missing")) == {}


def test_recommend_jobs_from_pdf_end_to_end(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    clear_job_cache()
    pdf_path = _create_pdf(
        tmp_path / "candidate.pdf",
        "Frontend Developer with React and TypeScript experience. Remote preferred.",
    )

    fake_profile = ResumeProfile(
        summary="Frontend developer",
        target_roles=["Frontend Developer"],
        skills=["React", "TypeScript"],
        preferred_location="Remote",
        remote_preferred=True,
        search_keywords=["React", "TypeScript"],
    )

    sample_jobs = [
        {
            "id": "1",
            "title": "React Frontend Developer",
            "company": "RemoteCo",
            "location": "Remote",
            "description": "React and TypeScript role.",
            "remote": True,
        },
        {
            "id": "2",
            "title": "Java Engineer",
            "company": "OnSiteCo",
            "location": "Berlin",
            "description": "Java Spring Boot.",
            "remote": False,
        },
    ]

    class _FakeJobAPI:
        is_configured = True

        async def search(self, query: str, location: str = "", limit: int = 20):
            assert query == "Frontend Developer"
            assert location == "Remote"
            assert limit == 5
            return sample_jobs

    monkeypatch.setattr(recommend_jobs, "analyze_resume_text", lambda _text: fake_profile)
    monkeypatch.setattr(recommend_jobs, "JobAPI", _FakeJobAPI)

    result = asyncio.run(recommend_jobs.recommend_jobs_from_pdf(str(pdf_path), limit=5))

    assert result["total_found"] == 2
    assert result["total_after_filter"] == 1
    assert result["jobs"][0]["id"] == "1"
    assert result["note"] == ""
