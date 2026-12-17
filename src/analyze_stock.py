"""CLI entry point for fetching stock data, computing indicators, and plotting charts."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from data_pipeline import fetch_stock_data  # noqa: E402
from indicators import add_all_indicators  # noqa: E402
from plotting import plot_technical_analysis  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compute equity technical indicators and generate charts.")
    parser.add_argument("--symbol", default="IOC.NS", help="Ticker symbol (e.g., IOC.NS, AAPL, RELIANCE.NS)")
    parser.add_argument("--start", default="2023-01-01", help="Start date (YYYY-MM-DD)")
    parser.add_argument("--end", default=None, help="End date (YYYY-MM-DD), defaults to latest available")
    parser.add_argument("--sma", type=int, default=20, help="SMA window (default: 20)")
    parser.add_argument("--ema", type=int, default=20, help="EMA span (default: 20)")
    parser.add_argument("--rsi", type=int, default=14, help="RSI window (default: 14)")
    parser.add_argument("--out", default=None, help="Optional path to save the chart PNG")
    parser.add_argument("--show", action="store_true", help="Display the Matplotlib window interactively")
    args = parser.parse_args(argv)

    df = fetch_stock_data(args.symbol, start_date=args.start, end_date=args.end)
    enriched = add_all_indicators(df, sma_window=args.sma, ema_window=args.ema, rsi_window=args.rsi, bb_window=args.sma)

    out_path = args.out or f"charts/{args.symbol.replace('.', '_')}_analysis.png"
    plot_technical_analysis(enriched, symbol=args.symbol, save_path=out_path, show=args.show)

    latest = enriched.iloc[-1]
    bull_crosses = int((enriched["MACD_Cross"] == 1).sum())
    bear_crosses = int((enriched["MACD_Cross"] == -1).sum())
    print(f"Analyzed {len(enriched)} trading sessions for {args.symbol}")
    print(f"Latest Close: {latest['Close']:.2f} | SMA({args.sma}): {latest['SMA']:.2f} | RSI({args.rsi}): {latest['RSI']:.1f}")
    print(f"MACD crossovers: {bull_crosses} bullish, {bear_crosses} bearish")
    print(f"Saved chart -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
