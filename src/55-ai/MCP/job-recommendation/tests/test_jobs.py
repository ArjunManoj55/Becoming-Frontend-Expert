from job_finder_mcp.models.job import Job
from job_finder_mcp.tools.filter_jobs import filter_jobs


def test_job_to_dict() -> None:
    job = Job(
        id="123",
        title="Python Developer",
        company="Example",
        remote=True,
    )

    assert job.to_dict()["id"] == "123"


def test_filter_jobs_by_location_and_remote() -> None:
    jobs = [
        {
            "title": "Python Developer",
            "company": "Example",
            "location": "Remote",
            "remote": True,
        },
        {
            "title": "Frontend Developer",
            "company": "Example",
            "location": "London",
            "remote": False,
        },
    ]

    assert len(filter_jobs(jobs, location="remote", remote=True)) == 1
