# fetchers/greenhouse.py
import httpx
from typing import Dict, Any, List

GH_BASE = "https://boards-api.greenhouse.io/v1/boards/{board}/jobs"

ENGINEERING_ALLOW = [
    "software", "backend", "front end", "frontend", "full stack", "full-stack",
    "platform", "infrastructure", "devops", "sre", "data engineer", "ml engineer",
    "systems", "security engineer", "android", "ios", "mobile", "site reliability"
]
ENGINEERING_DENY = ["account executive", "sales", "recruit", "marketing", "designer",
                    "finance", "operations", "support", "customer", "legal", "hr", "people"]


def is_engineering_role(title: str | None) -> bool:
    if not title:
        return False
    t = title.lower()
    if any(x in t for x in ENGINEERING_DENY):
        return False
    return any(x in t for x in ENGINEERING_ALLOW)


def clean_text(s: str) -> str:
    if not s:
        return s
    return s.replace("â€¢", "•").strip()


def is_california(loc: str) -> bool:
    if not loc:
        return False
    s = loc.lower()
    return (" california" in s) or (", ca" in s) or s.endswith(" ca") or ("remote" in s and "us" in s)


def normalize(job: Dict[str, Any], company_id: int) -> Dict[str, Any] | None:
    """Return a normalized row for the jobs table or None if it should be skipped."""

    loc_raw = (job.get("location") or {}).get("name", "") or ""
    loc = clean_text(loc_raw)
    # loc = (job.get("location") or {}).get("name", "") or ""
    if not is_california(loc):
        return None
    title = job.get("title")
    if not is_engineering_role(title):
        return None
    return {
        "company_id": company_id,
        "external_id": str(job["id"]),
        "title": job.get("title"),
        "location": loc,
        "remote": ("remote" in loc.lower()),
        "url": job.get("absolute_url"),
        "description": job.get("content", ""),
    }


async def fetch_greenhouse(board_token: str, content: bool = True) -> List[Dict[str, Any]]:
    """Return raw job dicts from Greenhouse; never raise on 404."""
    params = {"content": "true"} if content else {}
    url = GH_BASE.format(board=board_token)
    async with httpx.AsyncClient(timeout=20) as client:
        try:
            r = await client.get(url, params=params)
            if r.status_code == 404:
                print(
                    f"[greenhouse] board '{board_token}' not found (404), skipping.")
                return []
            r.raise_for_status()
            return r.json().get("jobs", [])
        except httpx.HTTPError as e:
            print(f"[greenhouse] error for board '{board_token}': {e}")
            return []
