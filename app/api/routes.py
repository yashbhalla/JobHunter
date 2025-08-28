from fastapi import APIRouter, Query
from sqlalchemy import select
from app.db.session import SessionLocal
from app.db.models import Job

router = APIRouter()


@router.get("/jobs")
def list_jobs(q: str | None = Query(default=None), limit: int = 50):
    sess = SessionLocal()
    rows = sess.execute(select(Job).order_by(
        Job.scraped_at.desc()).limit(limit)).scalars().all()

    def score(j: Job) -> int:
        if not q:
            return 0
        text = (j.title or "") + " " + (j.description or "")
        return text.lower().count(q.lower())
    items = sorted(rows, key=score, reverse=True)
    payload = [{
        "title": j.title, "location": j.location, "remote": j.remote,
        "url": j.url, "company_id": j.company_id
    } for j in items]
    sess.close()
    return {"count": len(payload), "results": payload}
