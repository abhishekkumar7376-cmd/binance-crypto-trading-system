from __future__ import annotations

import argparse
import json

from .config import Settings
from .exchange import BinancePublicClient
from .journal import PaperJournal
from .paper import paper_status
from .scanner import scan_watchlist


def main() -> None:
    parser = argparse.ArgumentParser(prog="binance-trader")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("scan", help="Scan configured Binance USDT spot pairs")
    sub.add_parser("status", help="Show paper journal and daily risk lock")
    args = parser.parse_args()

    settings = Settings()
    settings.validate()
    journal = PaperJournal(settings.journal_path)

    if args.command == "scan":
        client = BinancePublicClient(settings.binance_base_url)
        output = scan_watchlist(
            client, settings.watchlist, settings.kline_interval, settings.kline_limit
        )
        print(json.dumps(output, indent=2))
    elif args.command == "status":
        print(json.dumps(paper_status(journal, settings.starting_capital_inr), indent=2))


if __name__ == "__main__":
    main()
