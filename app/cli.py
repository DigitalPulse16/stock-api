"""
CLI entry point for scheduled morning briefings.

Usage:
    python -m app.cli send-briefing [--top-n 10] [--dry-run]
"""
import argparse
import json
import logging
import sys

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")

from app.services.screener import run_morning_scan
from app.services.notifier import send_briefing, format_briefing


def cmd_send_briefing(args):
    result = run_morning_scan(top_n=args.top_n)
    print(json.dumps({
        "scanned": result["scanned"],
        "failed": result["failed"],
        "actionable": result["actionable_count"],
        "market_open": result["market_open"],
    }))
    if args.dry_run or args.print_only:
        print(format_briefing(result))
        return 0
    status = send_briefing(result, dry_run=args.dry_run)
    print(json.dumps(status, indent=2, default=str))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="stock-api-cli")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("send-briefing", help="Run morning scan and send Telegram briefing")
    p.add_argument("--top-n", type=int, default=None)
    p.add_argument("--dry-run", action="store_true", help="Print message, do not send")
    p.add_argument("--print-only", action="store_true", help="Print formatted message only")
    p.set_defaults(func=cmd_send_briefing)

    args = parser.parse_args(argv)
    if args.top_n is None:
        from app.config import get_settings
        args.top_n = get_settings().BRIEFING_TOP_N
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())