"""Job listing models."""

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(slots=True)
class Job:
    id: str
    title: str
    company: str
    location: str = ""
    description: str = ""
    url: str = ""
    remote: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
