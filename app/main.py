
import asyncio
import hashlib
import time
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Response

logging.basicConfig(level=logging.INFO)

WAIT = 0.2
HASH_ITERATIONS = 200000


async def watchdog():
    """Стежить за затримками циклу подій."""
    while True:
        start = time.perf_counter()
        await asyncio.sleep(0.1)
        delay = time.perf_counter() - start - 0.1

        if delay > 0.05:
            logging.warning(
                "Event loop затримався на %.0f мс",
                delay * 1000
            )


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(watchdog())
    yield
    task.cancel()


app = FastAPI(
    title="Bicycle Rental Service",
    lifespan=lifespan
)


@app.middleware("http")
async def measure_time(request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed = (time.perf_counter() - start) * 1000
    response.headers["X-Process-Time"] = f"{elapsed:.2f}"
    return response


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/sync")
async def slow_sync() -> dict[str, float]:
    time.sleep(WAIT)
    return {"waited": WAIT}


@app.get("/async")
async def slow_async() -> dict[str, float]:
    await asyncio.sleep(WAIT)
    return {"waited": WAIT}


@app.get("/hash")
async def make_hash(text: str, response: Response) -> dict[str, str]:
    start_wall = time.perf_counter()
    start_cpu = time.process_time()

    digest = hashlib.pbkdf2_hmac(
        "sha256",
        text.encode(),
        b"lab01-salt",
        HASH_ITERATIONS
    ).hex()

    wall = (time.perf_counter() - start_wall) * 1000
    cpu = (time.process_time() - start_cpu) * 1000

    response.headers["X-CPU-Share"] = f"{cpu / wall:.2f}"

    return {"digest": digest}
