import csv
import httpx
import asyncio


async def check(board):
    url = f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs"
    async with httpx.AsyncClient(timeout=15) as c:
        r = await c.get(url)
        return board, r.status_code


async def main():
    with open("companies.csv") as f:
        reader = csv.DictReader(f)
        tasks = []
        for row in reader:
            if row["ats"] == "greenhouse":
                tasks.append(check(row["token"]))
        for board, code in await asyncio.gather(*tasks):
            print(f"{board}: {code}")

if __name__ == "__main__":
    asyncio.run(main())
