"""Send resume text to OpenAI and get back a ResumeProfile."""

import json

from openai import OpenAI

from job_finder_mcp.config.settings import settings
from job_finder_mcp.models.resume import ResumeProfile


PROMPT = """Read the resume and return ONLY a JSON object with:
- "summary": short 1-2 sentence summary
- "target_roles": list of 1-3 job titles
- "skills": list of skills from the resume
- "experience_years": whole number of years, or null
- "preferred_location": city/country, or ""
- "remote_preferred": true, false, or null
- "search_keywords": list of 3-8 keywords for job filtering"""


def analyze_resume_text(resume_text: str, client=None) -> ResumeProfile:
    """Ask OpenAI to read the resume text and fill a ResumeProfile."""
    if not resume_text.strip():
        raise ValueError("Resume text is empty.")

    # Use OpenAI directly (tests can pass a fake client instead).
    if client is None:
        if not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY is missing. Add it to your .env file.")
        client = OpenAI(api_key=settings.openai_api_key)

    # Call OpenAI and ask for a JSON reply.
    response = client.chat.completions.create(
        model=settings.openai_model,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": resume_text},
        ],
    )

    # Read the reply text and convert JSON -> Python dictionary.
    reply_text = response.choices[0].message.content or "{}"
    data = json.loads(reply_text)

    # Put the values into our ResumeProfile model.
    return ResumeProfile(
        summary=data.get("summary", ""),
        target_roles=data.get("target_roles", []),
        skills=data.get("skills", []),
        experience_years=data.get("experience_years"),
        preferred_location=data.get("preferred_location", ""),
        remote_preferred=data.get("remote_preferred"),
        search_keywords=data.get("search_keywords", []),
    )
