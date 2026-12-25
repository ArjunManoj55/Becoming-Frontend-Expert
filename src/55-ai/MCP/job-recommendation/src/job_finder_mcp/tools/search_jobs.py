"""Search for job listings."""

from job_finder_mcp.services.job_api import JobAPI


async def search_jobs(
    query: str,
    location: str = "",
    limit: int = 20,
) -> list[dict]:
    """Search for job listings matching a query and optional location.

    Use ``suggested_filters["query"]`` and ``suggested_filters["location"]``
    from ``analyze_resume`` to search based on a candidate's PDF resume.
    """
    return await JobAPI().search(query=query, location=location, limit=limit)
