import asyncio
import csv
from sqlalchemy import insert
from sqlalchemy.dialects.postgresql import insert as pg_insert
from app.db.session import SessionLocal
from app.db.models import Company, Job
from fetchers.greenhouse import fetch_greenhouse, normalize


def upsert_company(sess, name, ats, token):
    stmt = pg_insert(Company).values(name=name, ats=ats, token=token)
    stmt = stmt.on_conflict_do_nothing(index_elements=[Company.name])
    sess.execute(stmt)


async def ingest():
    sess = SessionLocal()
    # seed companies
    with open("companies.csv") as f:
        reader = csv.DictReader(f)
        for row in reader:
            upsert_company(sess, row["company"], row["ats"], row["token"])
    sess.commit()

    # fetch all
    companies = sess.query(Company).all()
    for c in companies:
        if c.ats == "greenhouse":
            jobs = await fetch_greenhouse(c.token, content=True)
            for raw in jobs:
                doc = normalize(raw, c.id)
                if not doc:
                    continue
                stmt = pg_insert(Job).values(**doc)
                stmt = stmt.on_conflict_do_nothing(
                    index_elements=[Job.company_id, Job.external_id])
                sess.execute(stmt)
    sess.commit()
    sess.close()

if __name__ == "__main__":
    asyncio.run(ingest())
