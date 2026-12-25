"""Retrieve details for a single job listing."""

from job_finder_mcp.services.job_api import JobAPI


async def get_job_details(job_id: str) -> dict:
    """Get full details for a single job identified by its ID or URL.

    Returns cached details immediately for jobs returned by ``search_jobs``
    or ``recommend_jobs_from_pdf``.
    """
    return await JobAPI().get_details(job_id)
