"""Filter job listings by location, remote status, and keywords."""


def filter_jobs(
    jobs: list[dict],
    location: str = "",
    remote: bool | None = None,
    keywords: list[str] | None = None,
) -> list[dict]:
    """Keep only jobs that match the given location, remote flag, and keywords."""
    result = []
    wanted_location = location.lower()
    wanted_keywords = [word.lower() for word in keywords] if keywords else []

    for job in jobs:
        if wanted_location and wanted_location not in str(job.get("location", "")).lower():
            continue

        if remote is not None and bool(job.get("remote")) != remote:
            continue

        if wanted_keywords:
            text = f"{job.get('title', '')} {job.get('company', '')} {job.get('description', '')}".lower()
            if not any(word in text for word in wanted_keywords):
                continue

        result.append(job)

    return result
