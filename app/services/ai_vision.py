"""
Phase 3: AI Vision analysis service.
Uses OpenAI GPT-4 Vision (or compatible model) to analyze uploaded chart screenshots.
"""
import base64
import logging
from typing import Dict, Any
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


def analyze_chart_image(image_bytes: bytes, mime_type: str = "image/png") -> Dict[str, Any]:
    """
    Phase 3 placeholder — sends a chart image to an AI vision model and
    returns structured analysis: detected patterns, trend, key observations.
    """
    if not settings.OPENAI_API_KEY:
        return {
            "status": "unavailable",
            "message": "OPENAI_API_KEY not configured. Set it in .env to enable AI chart analysis.",
            "patterns": [],
            "observations": [],
        }

    try:
        from openai import OpenAI
        client = OpenAI(api_key=settings.OPENAI_API_KEY)

        b64_image = base64.b64encode(image_bytes).decode("utf-8")

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a professional technical analyst. Analyze the stock chart image provided. "
                        "Identify: 1) visible chart patterns (head & shoulders, triangles, flags, wedges, etc.), "
                        "2) trend direction, 3) key support/resistance zones visible, 4) candlestick patterns, "
                        "5) overall bias. Be specific, concise, and objective. "
                        "Never guarantee future prices. Return JSON with keys: "
                        "patterns (list), trend, support_zones (list), resistance_zones (list), "
                        "bias (bullish/bearish/neutral), observations (list of strings)."
                    ),
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Analyze this stock chart:"},
                        {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{b64_image}"}},
                    ],
                },
            ],
            max_tokens=800,
            response_format={"type": "json_object"},
        )

        import json
        content = response.choices[0].message.content
        result = json.loads(content)
        result["status"] = "success"
        return result

    except Exception as e:
        logger.exception("AI chart analysis failed")
        return {
            "status": "error",
            "message": str(e),
            "patterns": [],
            "observations": [],
        }
