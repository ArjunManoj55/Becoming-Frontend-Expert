"""MCP tool that runs the full PDF -> LLM -> search -> filter pipeline."""

from typing import Any

from job_finder_mcp.services.job_api import JobAPI
from job_finder_mcp.services.llm_analyzer import analyze_resume_text
from job_finder_mcp.services.pdf_parser import extract_text_from_pdf
from job_finder_mcp.tools.filter_jobs import filter_jobs


async def recommend_jobs_from_pdf(
    pdf_path: str,
    limit: int = 20,
    remote_only: bool | None = None,
) -> dict[str, Any]:
    """Analyze a resume PDF, search matching jobs, and filter the results.

    This combines the smaller tools into one end-to-end workflow:
    1. Extract plain text from ``pdf_path`` using PyMuPDF.
    2. Use OpenAI to understand the resume and generate search filters.
    3. Search for jobs using those filters.
    4. Filter results by location, remote preference, and resume keywords.
    """
    # Step 1: Extract text from the PDF file.
    resume_text = extract_text_from_pdf(pdf_path)

    # Step 2: Ask the LLM to turn resume text into structured criteria.
    profile = analyze_resume_text(resume_text)
    filters = profile.to_search_filters()

    # Let the caller explicitly override the remote preference if desired.
    effective_remote = remote_only if remote_only is not None else filters["remote"]

    # Step 3: Search for candidate jobs.
    api = JobAPI()
    raw_jobs = await api.search(
        query=filters["query"],
        location=filters["location"],
        limit=limit,
    )

    # Step 4: Filter the jobs using the structured criteria.
    matched_jobs = filter_jobs(
        raw_jobs,
        location=filters["location"],
        remote=effective_remote,
        keywords=filters["keywords"] or None,
    )

    note = ""
    if not api.is_configured:
        note = (
            "Job search provider is not configured yet. "
            "Set APIFY_TOKEN and APIFY_ACTOR_ID in your .env file to fetch live jobs."
        )

    return {
        "profile": profile.to_dict(),
        "filters_used": {
            "query": filters["query"],
            "location": filters["location"],
            "remote": effective_remote,
            "keywords": filters["keywords"],
            "limit": limit,
        },
        "total_found": len(raw_jobs),
        "total_after_filter": len(matched_jobs),
        "jobs": matched_jobs,
        "note": note,
    }
