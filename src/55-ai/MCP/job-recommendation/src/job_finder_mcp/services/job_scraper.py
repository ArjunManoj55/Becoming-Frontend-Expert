"""Placeholder for scraping a single job listing page by URL.

Not implemented yet — right now job details come from the cache filled by
search_jobs() / recommend_jobs_from_pdf() inside services/job_api.py.
"""

from typing import Any


async def scrape_job(url: str) -> dict[str, Any]:
    """Future helper to fetch and parse one job listing directly from its URL."""
    del url  # Marks the parameter as intentionally unused for now.
    return {}
