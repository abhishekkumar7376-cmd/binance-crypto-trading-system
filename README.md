# Binance Crypto Trading System

A local-first, **paper-trading-only** Binance USDT spot scanner and research toolkit.

This is an adaptation, not a port of the original US-equity/Alpaca workflow. It uses Binance public market data and does not place orders.

## Safety contract

- Spot markets only. No margin, futures, leverage, or short selling.
- Paper trading is the only execution mode. There is no live order endpoint in this project.
- Starting reference capital: ₹25,000.
- Planned risk ceiling: 0.5% of capital per trade (₹125 initially).
- Daily loss lock: 1% of capital (₹250 initially).
- Risk sizing uses a stop distance and a conservative INR/USDT conversion. The application refuses to size a trade when required inputs are missing or invalid.
- Limits are enforced in the application, but paper simulations are not guarantees of execution quality or future results.

## Features in this first scaffold

- Binance public spot exchange metadata and klines.
- Scanner for configured USDT pairs.
- EMA 9/20/50/200, RSI, MACD, Bollinger Bands, rolling VWAP and volume ratio.
- Basic market-structure, breakout/retest and liquidity-sweep context flags.
- Deterministic risk sizing and daily paper-loss lock.
- JSONL paper-trade journal.
- Backtest module with next-bar execution assumptions and fee/slippage settings.
- Optional Telegram alert delivery.
- CLI commands for market scan and paper portfolio status.

## Requirements

- Python 3.11+
- macOS, Linux, or Windows
- Internet for public Binance market data
- Optional Telegram bot token and chat ID for alerts

## Setup (macOS)

```bash
git clone https://github.com/abhishekkumar7376-cmd/binance-crypto-trading-system.git
cd binance-crypto-trading-system
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
cp .env.example .env
```

No Binance API key is required. The application uses public endpoints only.

## Run

```bash
# Inspect supported symbols and run the watchlist scan
binance-trader scan

# Check current paper ledger and risk lock
binance-trader status

# Run unit tests
pytest
```

Default watchlist: BTCUSDT, ETHUSDT, SOLUSDT, BNBUSDT, XRPUSDT. These are a starting universe, not buy recommendations.

## Configuration

Edit `.env` or export environment variables. Never put secrets in source control.

- `STARTING_CAPITAL_INR=25000`
- `RISK_PER_TRADE_PCT=0.005`
- `DAILY_LOSS_LIMIT_PCT=0.01`
- `WATCHLIST=BTCUSDT,ETHUSDT,SOLUSDT,BNBUSDT,XRPUSDT`
- `KLINE_INTERVAL=1h`
- `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` are optional.

The initial version uses a configured INR-per-USDT conversion for conservative sizing. Replace it with a verified FX source before relying on currency conversions. Market data is not personalized investment advice.

## Project layout

```
src/binance_trader/
  config.py       Environment-backed configuration
  exchange.py     Public Binance Spot REST client
  indicators.py   Indicators from OHLCV data
  scanner.py      Watchlist scan and setup context
  risk.py         Risk sizing and daily loss controls
  journal.py      Append-only JSONL paper journal
  paper.py        Paper portfolio accounting
  backtest.py     Minimal historical simulation engine
  alerts.py       Optional Telegram notifications
  cli.py          Command-line interface
tests/            Unit tests; no network required
```

## Important limitations

The first version is a research and engineering scaffold, not a production trading system. It does not yet model order-book depth, exchange filters comprehensively, partial fills, queue position, outages, or tax accounting. Indicators and setup flags are descriptive, not validated predictive signals. Backtests must include fees, slippage, realistic candle sequencing, out-of-sample testing, and walk-forward validation before any conclusions.

## License

MIT. See [LICENSE](LICENSE).
