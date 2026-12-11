"""FastAPI entry point.

/healthz and /readyz are registered first and do not require a signed-in user.
/healthz only checks that the process is up. /readyz checks PostgreSQL.
"""

import logging
from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from sqlalchemy.exc import OperationalError as SAOperationalError

from app.db import dispose_engine, raw_database_url
from app.migrate import apply_migrations
from app.render import ROLE_MANAGER, page
from app.routes import router

log = logging.getLogger("tracker")
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    try:
        apply_migrations()
    except Exception as exc:
        log.error("migrations did not run: %s", type(exc).__name__)
    yield
    dispose_engine()


app = FastAPI(title="Requirements, Sprints and Tests Tracker", lifespan=lifespan)


@app.get("/healthz")
def healthz() -> PlainTextResponse:
    return PlainTextResponse("ok")


@app.get("/readyz")
def readyz() -> PlainTextResponse:
    url = raw_database_url()
    if url is None:
        return PlainTextResponse("not ready", status_code=503)
    try:
        with psycopg.connect(url, connect_timeout=3) as conn:
            conn.execute("SELECT 1")
    except Exception:
        return PlainTextResponse("not ready", status_code=503)
    return PlainTextResponse("ok")


app.include_router(router)
app.mount("/static", StaticFiles(directory=str(Path(__file__).parent / "static")), name="static")


@app.exception_handler(SAOperationalError)
@app.exception_handler(psycopg.OperationalError)
async def database_down(request: Request, _exc: Exception) -> HTMLResponse:
    return page(
        request,
        "unavailable.html",
        ROLE_MANAGER,
        status_code=503,
    )
