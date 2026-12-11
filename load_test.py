
import asyncio
import time
import statistics
import sys
from pathlib import Path

import httpx


async def main():
    route = sys.argv[1] if len(sys.argv) > 1 else "sync"
    duration = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    clients = int(sys.argv[3]) if len(sys.argv) > 3 else 10

    url = f"http://127.0.0.1:8000/{route}"
    if route == "hash":
        url += "?text=test"
    results = []
    statuses = {}
    errors = 0
    deadline = time.perf_counter() + duration

    async with httpx.AsyncClient(timeout=30) as client:

        async def worker():
            nonlocal errors

            while time.perf_counter() < deadline:
                start = time.perf_counter()

                try:
                    response = await client.get(url)
                    elapsed = (time.perf_counter() - start) * 1000

                    results.append(elapsed)
                    statuses[response.status_code] = (
                        statuses.get(response.status_code, 0) + 1
                    )

                except Exception:
                    errors += 1

        start_total = time.perf_counter()

        await asyncio.gather(
            *(worker() for _ in range(clients))
        )

        total = time.perf_counter() - start_total

    results.sort()

    def percentile(p):
        if not results:
            return 0
        index = int((len(results) - 1) * p)
        return results[index]

    rps = len(results) / total if total else 0

    report = f"""
Маршрут: /{route}
Тривалість: {duration} секунд
Клієнтів: {clients}
Усього запитів: {len(results)}
Requests/sec: {rps:.2f}
p50: {percentile(0.50):.2f} ms
p95: {percentile(0.95):.2f} ms
p99: {percentile(0.99):.2f} ms
Статуси: {statuses}
Помилки: {errors}
"""

    print(report)

    Path("measurements").mkdir(exist_ok=True)
    import datetime
    filename = f"measurements/{route}_{duration}s_{clients}c_{datetime.datetime.now():%H%M%S}.txt"
    Path(filename).write_text(report, encoding="utf-8")

    print(f"Звіт збережено: {filename}")


asyncio.run(main())
