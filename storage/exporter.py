import csv
import json
from dataclasses import asdict, dataclass

from models.job import JobPosting

def save_to_json(jobs: list[JobPosting], filepath: str) -> None:
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump([asdict(job) for job in jobs], f, indent=2, ensure_ascii=False)


def save_to_csv(jobs: list[JobPosting], filepath: str) -> None:
    if not jobs:
        return
    fieldnames = list(asdict(jobs[0]).keys())
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for job in jobs:
            writer.writerow(asdict(job))