from typing import Optional
import requests

from config import HEADERS, TIMEOUT_SECONDS
from models.job import JobPosting
from utils.text_helpers import infer_workplace_type, strip_html

#TODO add feature that doesn't save the entry unless the job title includes one of titles given
def fetch_greenhouse_jobs(board_token: str, acceptedTitles: list, company_name: Optional[str] = None) -> list[JobPosting]: 
    """
    Fetch live postings from a company's public Greenhouse Job Board API.
    Find board_token from: https://boards.greenhouse.io/{board_token}
    """
    url = f"https://boards-api.greenhouse.io/v1/boards/{board_token}/jobs"
    response = requests.get(
        url,
        params={"content": "true"},  # Include full job description HTML
        headers=HEADERS,
        timeout=TIMEOUT_SECONDS,
    )
    response.raise_for_status()

    raw_jobs = response.json().get("jobs", [])
    normalized: list[JobPosting] = []

    for item in raw_jobs:
        accepted = False
        for i in acceptedTitles:
            if i.lower() in item.get("title", "").lower() or i=='*':
                accepted=True
                break


        if accepted:
            location_name = (item.get("location") or {}).get("name") or "Unspecified"
            departments = item.get("departments") or []
            dept_name = departments[0].get("name", "General") if departments else "General"

            # Greenhouse returns ISO timestamps like "2026-11-18T14:22:00-05:00"
            raw_date = item.get("updated_at")
            posted_date = raw_date[:10] if raw_date else None

            normalized.append(
                JobPosting(
                    id=f"gh_{board_token}_{item.get('id')}",
                    source="greenhouse",
                    company=company_name or board_token.title(),
                    title=item.get("title", "").strip(),
                    location=location_name,
                    department=dept_name,
                    workplace_type=infer_workplace_type(location_name),
                    url=item.get("absolute_url", ""),
                    posted_at=posted_date,
                    salary_min=None,  # Greenhouse rarely exposes structured salary fields
                    salary_max=None,
                    salary_currency=None,
                    description=strip_html(item.get("content", "")),
                )
            )

    return normalized