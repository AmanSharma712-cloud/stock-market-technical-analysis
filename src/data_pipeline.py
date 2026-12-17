"""Equity price data ingestion and time-series cleaning."""

from __future__ import annotations

import pandas as pd
import yfinance as pd_yf


def clean_price_data(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize downloaded OHLCV columns, sort timestamps, and remove empty rows."""
    if df.empty:
        return df

    cleaned = df.copy()
    if isinstance(cleaned.columns, pd.MultiIndex):
        cleaned.columns = cleaned.columns.get_level_values(0)

    cleaned.index = pd.to_datetime(cleaned.index)
    cleaned = cleaned[~cleaned.index.duplicated(keep="last")].sort_index()

    price_cols = [c for c in ("Open", "High", "Low", "Close", "Adj Close", "Volume") if c in cleaned.columns]
    cleaned = cleaned[price_cols].ffill().dropna(subset=["Close"])
    return cleaned


def fetch_stock_data(symbol: str, start_date: str, end_date: str | None = None, interval: str = "1d") -> pd.DataFrame:
    """Fetch historical or live equity OHLCV data via yfinance and return a cleaned DataFrame."""
    raw = pd_yf.download(symbol, start=start_date, end=end_date, interval=interval, progress=False, auto_adjust=False)
    if raw.empty:
        raise ValueError(f"No market data returned for symbol '{symbol}' ({start_date} to {end_date or 'latest'}).")
    return clean_price_data(raw)
