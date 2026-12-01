"""
Telegram (and optional WhatsApp) notifier for the morning intraday briefing.
"""
import logging
import time
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone, timedelta

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

IST = timezone(timedelta(hours=5, minutes=30))
TELEGRAM_API = "https://api.telegram.org/bot{token}/{method}"
MAX_TG_LEN = 4000


def _fmt_num(n, d=2):
    if n is None:
        return "—"
    try:
        return f"{float(n):,.{d}f}"
    except (TypeError, ValueError):
        return str(n)


def format_briefing(result: Dict[str, Any]) -> str:
    """Build a Telegram Markdown message from a scan result."""
    lines: List[str] = []
    now = datetime.now(IST)
    lines.append(f"🌅 *Morning Intraday Scan* — {now.strftime('%a %d %b %Y')}")
    lines.append(f"Scanned: {result.get('scanned', 0)} | Failed: {result.get('failed', 0)} | "
                f"Actionable: {result.get('actionable_count', 0)} | "
                f"Market: {'OPEN' if result.get('market_open') else 'CLOSED'}")
    lines.append("")

    picks = result.get("top_picks") or []
    if not picks:
        lines.append("No actionable picks today.")
    else:
        lines.append(f"🎯 *Top {len(picks)} Picks*")
        for i, p in enumerate(picks, 1):
            action = p.get("action", "WATCH")
            emoji = "🟢" if action == "BUY" else ("🔴" if action == "SELL" else "🟡")
            lines.append("")
            lines.append(f"{i}. {emoji} *{p.get('display_symbol')}* — {action}  (score {p.get('intraday_score')})")
            lines.append(f"   Price: ₹{_fmt_num(p.get('current_price'))} | Open: ₹{_fmt_num(p.get('open_price'))} | "
                         f"Gap: {p.get('gap_pct', 0):+.2f}%")
            lines.append(f"   Entry: ₹{_fmt_num(p.get('entry_price'))} | Target: ₹{_fmt_num(p.get('target_price'))} | "
                         f"SL: ₹{_fmt_num(p.get('stop_loss'))} | R:R {p.get('risk_reward', '—')}")
            lines.append(f"   Sup: ₹{_fmt_num(p.get('key_support'))} | Res: ₹{_fmt_num(p.get('key_resistance'))} | "
                         f"RSI {p.get('rsi')} | Vol {p.get('volume_ratio')}x | VWAP ₹{_fmt_num(p.get('vwap'))}")
            if p.get("breakout"):
                lines.append(f"   ⚡ Breakout: {p.get('breakout_direction')}")
            if p.get("orb_breakout"):
                lines.append(f"   🌅 ORB: {p.get('orb_breakout')}")
            reasons = p.get("reasons") or []
            if reasons:
                lines.append(f"   • " + " | ".join(reasons[:3]))
            warns = p.get("warnings") or []
            if warns:
                lines.append(f"   ⚠ " + " | ".join(warns[:2]))

    watch = result.get("watchlist") or []
    if watch:
        lines.append("")
        lines.append("👀 *Watchlist*")
        for p in watch[:8]:
            lines.append(f"   {p.get('display_symbol')}: ₹{_fmt_num(p.get('current_price'))} (RSI {p.get('rsi')})")

    lines.append("")
    lines.append("_Intraday suggestions are informational only, not financial advice. Do your own research._")
    return "\n".join(lines)


def _split_message(text: str, limit: int = MAX_TG_LEN) -> List[str]:
    if len(text) <= limit:
        return [text]
    chunks: List[str] = []
    cur: List[str] = []
    cur_len = 0
    for line in text.split("\n"):
        if cur_len + len(line) + 1 > limit and cur:
            chunks.append("\n".join(cur))
            cur = []
            cur_len = 0
        cur.append(line)
        cur_len += len(line) + 1
    if cur:
        chunks.append("\n".join(cur))
    return chunks


def send_telegram(text: str, dry_run: Optional[bool] = None) -> Dict[str, Any]:
    """Send a message to Telegram. Returns status dict."""
    if dry_run is None:
        dry_run = settings.BRIEFING_DRY_RUN

    if dry_run or not settings.ENABLE_TELEGRAM:
        logger.info("Telegram dry-run / disabled. Message length=%d", len(text))
        print("=" * 60)
        print(text)
        print("=" * 60)
        return {"channel": "telegram", "status": "dry_run", "length": len(text)}

    if not settings.TELEGRAM_BOT_TOKEN or not settings.TELEGRAM_CHAT_ID:
        return {"channel": "telegram", "status": "error", "error": "TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID not set"}

    url = TELEGRAM_API.format(token=settings.TELEGRAM_BOT_TOKEN, method="sendMessage")
    results = []
    for chunk in _split_message(text):
        payload = {
            "chat_id": settings.TELEGRAM_CHAT_ID,
            "text": chunk,
            "parse_mode": "Markdown",
            "disable_web_page_preview": True,
        }
        for attempt in range(3):
            try:
                with httpx.Client(timeout=30) as client:
                    r = client.post(url, json=payload)
                if r.status_code == 200:
                    results.append({"status": "sent", "len": len(chunk)})
                    break
                else:
                    logger.warning("Telegram HTTP %s: %s", r.status_code, r.text[:200])
                    time.sleep(2 ** attempt)
            except Exception as exc:
                logger.warning("Telegram attempt %d failed: %s", attempt + 1, exc)
                time.sleep(2 ** attempt)
        else:
            results.append({"status": "failed", "len": len(chunk)})
    overall = "sent" if all(r.get("status") == "sent" for r in results) else "partial_or_failed"
    return {"channel": "telegram", "status": overall, "chunks": len(results), "details": results}


def send_briefing(result: Dict[str, Any], dry_run: Optional[bool] = None) -> Dict[str, Any]:
    """Format + send the scan result to all enabled channels."""
    text = format_briefing(result)
    out = {}
    if settings.ENABLE_TELEGRAM or (dry_run is True) or settings.BRIEFING_DRY_RUN:
        out["telegram"] = send_telegram(text, dry_run=dry_run)
    return out