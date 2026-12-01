from fastapi import APIRouter, HTTPException, status, UploadFile, File, Form
from typing import Optional
from app.schemas.analysis import AnalysisRequest, AnalysisResponse, AnalysisType
from app.schemas.screener import ScanRequest, MorningScanResponse
from app.services.analysis_service import run_analysis
from app.services.screener import run_morning_scan
from app.services.notifier import send_briefing, format_briefing
from app.services.ai_vision import analyze_chart_image
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/analysis", tags=["Analysis"])

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/jpg", "image/png", "image/webp", "image/gif"}
MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post(
    "/technical",
    response_model=AnalysisResponse,
    summary="Run technical analysis on a stock symbol",
)
def technical_analysis(request: AnalysisRequest) -> AnalysisResponse:
    try:
        result = run_analysis(request)
        logger.info(f"Analysis complete for {request.symbol}: {result.bias} @ {result.confidence_score}%")
        return result
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.exception(f"Unexpected error analysing {request.symbol}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}",
        )


@router.get(
    "/technical/{symbol}",
    response_model=AnalysisResponse,
    summary="Quick GET for swing analysis",
)
def technical_analysis_get(symbol: str) -> AnalysisResponse:
    return technical_analysis(AnalysisRequest(symbol=symbol))


@router.post(
    "/intraday-picks",
    response_model=MorningScanResponse,
    summary="Morning opening intraday screener - best NSE shares for the day",
)
def intraday_picks(request: ScanRequest) -> MorningScanResponse:
    try:
        result = run_morning_scan(request.symbols, request.top_n)
        # convert dicts to schema
        from app.schemas.screener import IntradayPick
        result["top_picks"] = [IntradayPick(**p) for p in result["top_picks"]]
        result["watchlist"] = [IntradayPick(**p) for p in result["watchlist"]]
        return MorningScanResponse(**result)
    except Exception as e:
        logger.exception("Intraday scan failed")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Scan failed: {str(e)}",
        )


@router.get(
    "/intraday-picks",
    response_model=MorningScanResponse,
    summary="Quick GET intraday picks (default universe)",
)
def intraday_picks_get(top_n: int = 10) -> MorningScanResponse:
    return intraday_picks(ScanRequest(top_n=top_n))


@router.post(
    "/briefing/send-now",
    summary="Run morning scan and send Telegram briefing now (manual trigger)",
)
def briefing_send_now(top_n: int = 10, dry_run: bool = False):
    try:
        result = run_morning_scan(top_n=top_n)
        from app.schemas.screener import IntradayPick, MorningScanResponse
        result["top_picks"] = [IntradayPick(**p) for p in result["top_picks"]]
        result["watchlist"] = [IntradayPick(**p) for p in result["watchlist"]]
        scan_resp = MorningScanResponse(**result)
        status = send_briefing(scan_resp.model_dump(), dry_run=dry_run)
        return {"scan": scan_resp.model_dump(), "delivery": status}
    except Exception as e:
        logger.exception("Briefing send failed")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get(
    "/briefing/preview",
    summary="Preview the Telegram briefing text without sending",
)
def briefing_preview(top_n: int = 10):
    try:
        result = run_morning_scan(top_n=top_n)
        from app.schemas.screener import IntradayPick, MorningScanResponse
        result["top_picks"] = [IntradayPick(**p) for p in result["top_picks"]]
        result["watchlist"] = [IntradayPick(**p) for p in result["watchlist"]]
        scan_resp = MorningScanResponse(**result)
        return {"text": format_briefing(scan_resp.model_dump())}
    except Exception as e:
        logger.exception("Briefing preview failed")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post(
    "/chart-image",
    summary="Analyze an uploaded chart screenshot using AI vision",
    description=(
        "Upload a chart screenshot (PNG/JPG/WEBP). "
        "Optionally also provide a symbol + analysis_type to combine with technical analysis. "
        "Requires OPENAI_API_KEY to be set in .env."
    ),
)
async def analyze_chart(
    file: UploadFile = File(..., description="Chart image — PNG, JPG, or WEBP"),
    symbol: Optional[str] = Form(None, description="Optional stock symbol for combined analysis"),
    analysis_type: Optional[str] = Form("swing", description="intraday | swing | longterm"),
):
    # Validate content type
    content_type = file.content_type or ""
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type '{content_type}'. Upload PNG, JPG, or WEBP.",
        )

    image_bytes = await file.read()

    if len(image_bytes) > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Image too large. Maximum size is 10 MB.",
        )

    if len(image_bytes) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    # AI vision analysis
    vision_result = analyze_chart_image(image_bytes, content_type)

    # Optional: combine with technical analysis if symbol provided
    technical_result = None
    if symbol and symbol.strip():
        try:
            atype = AnalysisType(analysis_type) if analysis_type else AnalysisType.swing
            technical_result = run_analysis(AnalysisRequest(symbol=symbol.strip(), analysis_type=atype))
        except Exception as e:
            logger.warning(f"Technical analysis failed for {symbol} alongside chart upload: {e}")

    return {
        "vision_analysis": vision_result,
        "technical_analysis": technical_result.model_dump() if technical_result else None,
        "symbol": symbol,
        "filename": file.filename,
    }
