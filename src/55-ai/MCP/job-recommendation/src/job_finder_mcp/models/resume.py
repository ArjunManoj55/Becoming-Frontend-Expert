"""Resume profile model extracted from a candidate's PDF."""

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(slots=True)
class ResumeProfile:
    """Structured job-search profile understood from a resume PDF."""

    summary: str = ""
    target_roles: list[str] = field(default_factory=list)
    skills: list[str] = field(default_factory=list)
    experience_years: int | None = None
    preferred_location: str = ""
    remote_preferred: bool | None = None
    search_keywords: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_search_filters(self) -> dict[str, Any]:
        """Turn this profile into inputs for search_jobs and filter_jobs."""
        keywords: list[str] = []
        seen: set[str] = set()

        for word in [*self.search_keywords, *self.skills]:
            cleaned = word.strip()
            key = cleaned.casefold()
            if cleaned and key not in seen:
                seen.add(key)
                keywords.append(cleaned)

        if self.target_roles:
            query = self.target_roles[0].strip()
        elif keywords:
            query = keywords[0]
        else:
            query = ""

        return {
            "query": query,
            "location": self.preferred_location.strip(),
            "remote": self.remote_preferred,
            "keywords": keywords,
        }
