import html
import re
from typing import Optional

def strip_html(raw_html: str) -> str:
    """Unescape HTML entities and remove tags to produce searchable plain text."""
    if not raw_html:
        return ""
    unescaped = html.unescape(raw_html)
    no_tags = re.sub(r"<[^>]+>", " ", unescaped)
    return re.sub(r"\s+", " ", no_tags).strip()


def infer_workplace_type(location: str, explicit_type: Optional[str] = None) -> str:
    """Normalize work mode into one of four consistent labels."""
    if explicit_type:
        cleaned = explicit_type.strip().lower()
        if cleaned in {"remote", "hybrid", "on-site"}:
            return cleaned
    loc_lower = location.lower()
    if "remote" in loc_lower:
        return "remote"
    if "hybrid" in loc_lower:
        return "hybrid"
    return "unspecified"