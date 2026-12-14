from dataclasses import dataclass
from typing import Optional

@dataclass
class JobPosting:
    id: str
    source: str
    company: str
    title: str
    location: str
    department: str
    workplace_type: str       # "remote", "hybrid", "on-site", or "unspecified"
    url: str
    posted_at: Optional[str]  # ISO 8601 date string (YYYY-MM-DD) for easy sorting
    salary_min: Optional[int]
    salary_max: Optional[int]
    salary_currency: Optional[str]
    description: str