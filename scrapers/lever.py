from datetime import datetime, timezone
from typing import Optional
import requests

from config import HEADERS, TIMEOUT_SECONDS
from models.job import JobPosting
from utils.text_helpers import infer_workplace_type

def fetch_lever_jobs(company_slug: str, acceptedTitles: list, company_name: Optional[str] = None) -> list[JobPosting]:
    """
    Fetch live postings from a company's public Lever Postings API.
    Find company_slug from: https://jobs.lever.co/{company_slug}
    """
    url = f"https://api.lever.co/v0/postings/{company_slug}"
    response = requests.get(
        url,
        params={"mode": "json"},
        headers=HEADERS,
        timeout=TIMEOUT_SECONDS,
    )
    response.raise_for_status()

    raw_jobs = response.json()
    normalized: list[JobPosting] = []

    for item in raw_jobs:

        #Check if job title fits the filter
        accepted = False
        for i in acceptedTitles:
            if i.lower() in item.get("title", "").lower() or i=='*':
                accepted=True
                break


        if accepted:
            categories = item.get("categories") or {}
            location_name = categories.get("location") or "Unspecified"
            dept_name = categories.get("department") or categories.get("team") or "General"

            # Lever returns createdAt as Unix epoch milliseconds
            created_ms = item.get("createdAt")
            posted_date = (
                datetime.fromtimestamp(created_ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d")
                if created_ms
                else None
            )

            # salaryRange is optional and only present when the employer sets it
            salary = item.get("salaryRange") or {}

            normalized.append(
                JobPosting(
                    id=f"lv_{company_slug}_{item.get('id')}",
                    source="lever",
                    company=company_name or company_slug.title(),
                    title=item.get("text", "").strip(),
                    location=location_name,
                    department=dept_name,
                    workplace_type=infer_workplace_type(location_name, item.get("workplaceType")),
                    url=item.get("hostedUrl") or item.get("applyUrl") or "",
                    posted_at=posted_date,
                    salary_min=salary.get("min"),
                    salary_max=salary.get("max"),
                    salary_currency=salary.get("currency"),
                    description=(item.get("descriptionPlain") or "").strip(),
                )
            )

    return normalized