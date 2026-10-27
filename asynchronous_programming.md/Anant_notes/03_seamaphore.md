What Is a Semaphore?

A semaphore is a counter that controls how many tasks can access something at the same time.

It allows you to limit concurrency.

Think of it like:
```text
A room with only N seats.
Only N tasks can enter.
Others must wait until a seat is free.
```

# ⚡ Real-World Example with HTTPX

Limit to 50 parallel requests:
```python
import asyncio
import httpx

sem = asyncio.Semaphore(50)

async def fetch(i, client):
    async with sem:
        r = await client.get("https://httpbin.org/get")
        return r.status_code

async def main():
    async with httpx.AsyncClient() as client:
        tasks = [fetch(i, client) for i in range(500)]
        results = await asyncio.gather(*tasks)

asyncio.run(main())
```

- ✔ No connection pool explosion
- ✔ No timeout storms
- ✔ Avoids server overload