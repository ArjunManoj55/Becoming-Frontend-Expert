"""Fetch job listings from Apify and save them in memory for details."""

import asyncio

from apify_client import ApifyClient

from job_finder_mcp.config.settings import settings
from job_finder_mcp.models.job import Job
from job_finder_mcp.utils.helpers import clean_text


# Saves jobs from recent searches so get_job_details() can find them fast.
_JOB_CACHE = {}


def clear_job_cache() -> None:
    """Clear all saved jobs from memory."""
    _JOB_CACHE.clear()


def normalize_job(raw: dict) -> Job:
    """Turn one raw Apify job dictionary into our standard Job model."""
    title = clean_text(str(raw.get("title") or raw.get("positionName") or raw.get("jobTitle") or ""))
    company = clean_text(str(raw.get("company") or raw.get("companyName") or raw.get("organization") or ""))
    location = clean_text(str(raw.get("location") or raw.get("formattedLocation") or raw.get("city") or ""))
    description = clean_text(str(raw.get("description") or raw.get("descriptionText") or raw.get("jobDescription") or ""))
    url = clean_text(str(raw.get("url") or raw.get("jobUrl") or raw.get("applyUrl") or raw.get("link") or ""))

    fallback_id = f"{company}-{title}".lower().replace(" ", "-")
    job_id = str(raw.get("id") or raw.get("jobId") or raw.get("job_id") or url or fallback_id)

    # Check if the job is remote.
    if isinstance(raw.get("remote"), bool):
        is_remote = raw["remote"]
    else:
        text = f"{raw.get('workplaceType', '')} {location} {title}".lower()
        is_remote = "remote" in text

    return Job(
        id=job_id,
        title=title,
        company=company,
        location=location,
        description=description,
        url=url,
        remote=is_remote,
    )


class JobAPI:
    """Simple wrapper around ApifyClient for searching jobs."""

    def __init__(self, client=None) -> None:
        self._client = client

    @property
    def is_configured(self) -> bool:
        return bool(self._client or (settings.apify_token and settings.apify_actor_id))

    def _run_actor(self, query: str, location: str, limit: int) -> list:
        client = self._client or ApifyClient(settings.apify_token)
        run = client.actor(settings.apify_actor_id).call(
            run_input={
                "query": query,
                "location": location,
                "maxItems": limit,
            }
        )
        if not run or not run.default_dataset_id:
            return []

        return list(client.dataset(run.default_dataset_id).list_items(limit=limit).items)

    async def search(self, query: str, location: str = "", limit: int = 20) -> list[dict]:
        """Search jobs and return a list of normalized Job dictionaries."""
        if not self.is_configured:
            return []

        raw_items = await asyncio.to_thread(self._run_actor, query, location, limit)

        jobs = []
        for item in raw_items:
            if not isinstance(item, dict):
                continue

            job = normalize_job(item).to_dict()
            jobs.append(job)

            if job["id"]:
                _JOB_CACHE[job["id"]] = job
            if job["url"]:
                _JOB_CACHE[job["url"]] = job

        return jobs

    async def get_details(self, job_id: str) -> dict:
        """Return a saved job by its ID or URL, or {} if not found."""
        return _JOB_CACHE.get(job_id.strip(), {})
