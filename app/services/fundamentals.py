"""
Phase 2: Fundamental analysis service.
Analyzes revenue/profit growth, P/E, debt, ROE/ROCE, cash flow.
Produces a fundamental score (0–100).
"""
from typing import Dict, Any, Optional


def run_fundamental_analysis(info: Dict[str, Any]) -> Dict[str, Any]:
    """
    Placeholder — Phase 2 implementation.
    Accepts the info dict from yfinance and returns a fundamental score + reasons.
    """
    score = 0
    reasons = []
    max_score = 0

    pe = info.get("pe_ratio")
    roe = info.get("roe")
    debt_to_equity = info.get("debt_to_equity")
    free_cash_flow = info.get("free_cash_flow")

    # P/E ratio scoring
    if pe is not None:
        max_score += 20
        if 0 < pe < 15:
            score += 20
            reasons.append(f"P/E ratio of {pe:.1f} is attractive (undervalued territory).")
        elif 15 <= pe <= 25:
            score += 15
            reasons.append(f"P/E ratio of {pe:.1f} is reasonable.")
        elif pe > 40:
            score += 5
            reasons.append(f"P/E ratio of {pe:.1f} is elevated — priced for high growth.")
        else:
            score += 10

    # ROE scoring
    if roe is not None:
        max_score += 20
        roe_pct = roe * 100
        if roe_pct >= 20:
            score += 20
            reasons.append(f"ROE of {roe_pct:.1f}% is excellent (>20%).")
        elif roe_pct >= 12:
            score += 12
            reasons.append(f"ROE of {roe_pct:.1f}% is acceptable.")
        else:
            score += 5
            reasons.append(f"ROE of {roe_pct:.1f}% is below benchmark.")

    # Debt scoring
    if debt_to_equity is not None:
        max_score += 20
        if debt_to_equity < 0.5:
            score += 20
            reasons.append(f"Debt/Equity of {debt_to_equity:.2f} — low leverage, strong balance sheet.")
        elif debt_to_equity < 1.5:
            score += 12
            reasons.append(f"Debt/Equity of {debt_to_equity:.2f} — manageable debt levels.")
        else:
            score += 3
            reasons.append(f"Debt/Equity of {debt_to_equity:.2f} — high leverage, monitor carefully.")

    # Free cash flow
    if free_cash_flow is not None:
        max_score += 20
        if free_cash_flow > 0:
            score += 20
            reasons.append("Positive free cash flow — company generates real cash.")
        else:
            score += 0
            reasons.append("Negative free cash flow — watch for cash burn.")

    fundamental_score = round((score / max_score * 100) if max_score > 0 else 50, 1)

    return {
        "fundamental_score": fundamental_score,
        "pe_ratio": pe,
        "roe": roe,
        "debt_to_equity": debt_to_equity,
        "free_cash_flow": free_cash_flow,
        "reasons": reasons,
    }
