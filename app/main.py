import logging
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.config import get_settings
from app.api.router import api_router

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logging.getLogger(__name__).info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")

    scheduler = None
    if settings.ENABLE_SCHEDULER:
        try:
            from apscheduler.schedulers.asyncio import AsyncIOScheduler
            from apscheduler.triggers.cron import CronTrigger
            import pytz

            ist = pytz.timezone("Asia/Kolkata")
            hh, mm = settings.BRIEFING_TIME.split(":")
            scheduler = AsyncIOScheduler(timezone=ist)

            async def _job():
                logging.getLogger(__name__).info("Running scheduled morning briefing")
                try:
                    from app.services.screener import run_morning_scan
                    from app.services.notifier import send_briefing
                    from app.schemas.screener import IntradayPick, MorningScanResponse
                    res = run_morning_scan(top_n=settings.BRIEFING_TOP_N)
                    res["top_picks"] = [IntradayPick(**p) for p in res["top_picks"]]
                    res["watchlist"] = [IntradayPick(**p) for p in res["watchlist"]]
                    scan_resp = MorningScanResponse(**res)
                    send_briefing(scan_resp.model_dump())
                except Exception as exc:
                    logging.getLogger(__name__).exception("Scheduled briefing failed: %s", exc)

            scheduler.add_job(_job, CronTrigger(hour=int(hh), minute=int(mm), day_of_week="mon-fri", timezone=ist))
            scheduler.start()
            logging.getLogger(__name__).info("Scheduler enabled: briefing at %s IST (Mon-Fri)", settings.BRIEFING_TIME)
        except Exception as exc:
            logging.getLogger(__name__).warning("Scheduler could not start: %s", exc)
            scheduler = None

    yield

    # Shutdown
    if scheduler is not None:
        try:
            scheduler.shutdown(wait=False)
        except Exception:
            pass


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "AI-powered Stock Market Analysis API. Supports intraday, swing, and long-term analysis. "
        "Returns technical indicators, trend analysis, support/resistance, patterns, and a bias score."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)

# Serve frontend — always mount, log the resolved path
import logging as _log
_log.getLogger(__name__).info(f"Static dir: {STATIC_DIR} — exists: {STATIC_DIR.exists()}")

app.mount("/static", StaticFiles(directory=str(STATIC_DIR), html=True), name="static")


@app.get("/", tags=["Frontend"], include_in_schema=False)
def frontend():
    index = STATIC_DIR / "index.html"
    if not index.exists():
        return {"error": f"index.html not found at {index}"}
    return FileResponse(str(index), media_type="text/html")


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}
