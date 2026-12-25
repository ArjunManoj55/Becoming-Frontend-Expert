"""MCP tool for reading a resume PDF and extracting job search filters."""

from typing import Any

from job_finder_mcp.services.llm_analyzer import analyze_resume_text
from job_finder_mcp.services.pdf_parser import extract_text_from_pdf


def analyze_resume(pdf_path: str) -> dict[str, Any]:
    """Read a resume PDF and use an LLM to extract job search filters.

    Returns both the structured candidate ``profile`` and ``suggested_filters``
    that can be passed directly into ``search_jobs`` and ``filter_jobs``.
    """
    resume_text = extract_text_from_pdf(pdf_path) #dont use any ai just a python parser
    profile = analyze_resume_text(resume_text) #use a ai model with prompt to extract job search filters from resume

    return {
        "profile": profile.to_dict(),
        "suggested_filters": profile.to_search_filters(),
    }
