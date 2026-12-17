"""Technical indicators (SMA, EMA, MACD, RSI, Bollinger Bands) and crossover signals."""

from __future__ import annotations

import numpy as np
import pandas as pd


def compute_sma(close: pd.Series, window: int = 20) -> pd.Series:
    """Simple Moving Average over `window` periods."""
    return close.rolling(window=window, min_periods=window).mean()


def compute_ema(close: pd.Series, span: int = 20) -> pd.Series:
    """Exponential Moving Average over `span` periods."""
    return close.ewm(span=span, adjust=False).mean()


def compute_macd(
    close: pd.Series,
    short_window: int = 12,
    long_window: int = 26,
    signal_window: int = 9,
) -> pd.DataFrame:
    """Compute MACD line, signal line, and histogram."""
    short_ema = compute_ema(close, span=short_window)
    long_ema = compute_ema(close, span=long_window)
    macd = short_ema - long_ema
    signal = macd.ewm(span=signal_window, adjust=False).mean()
    hist = macd - signal
    return pd.DataFrame({"MACD": macd, "MACD_Signal": signal, "MACD_Hist": hist}, index=close.index)


def compute_rsi(close: pd.Series, window: int = 14) -> pd.Series:
    """Relative Strength Index (0-100) using rolling average gains and losses."""
    delta = close.diff()
    gain = delta.clip(lower=0.0)
    loss = (-delta).clip(lower=0.0)

    avg_gain = gain.rolling(window=window, min_periods=window).mean()
    avg_loss = loss.rolling(window=window, min_periods=window).mean()

    rs = avg_gain / avg_loss.replace(0.0, np.nan)
    rsi = 100.0 - (100.0 / (1.0 + rs))
    rsi = rsi.where(avg_loss != 0.0, np.where(avg_gain == 0.0, 50.0, 100.0))
    return rsi.where(avg_loss.notna() & avg_gain.notna())


def compute_bollinger_bands(close: pd.Series, window: int = 20, num_std: float = 2.0) -> pd.DataFrame:
    """Middle SMA band with upper and lower standard-deviation envelopes."""
    mid = compute_sma(close, window=window)
    std = close.rolling(window=window, min_periods=window).std()
    return pd.DataFrame(
        {
            "BB_Mid": mid,
            "BB_Upper": mid + num_std * std,
            "BB_Lower": mid - num_std * std,
        },
        index=close.index,
    )


def add_all_indicators(
    df: pd.DataFrame,
    sma_window: int = 20,
    ema_window: int = 20,
    rsi_window: int = 14,
    bb_window: int = 20,
) -> pd.DataFrame:
    """Attach SMA, EMA, MACD, RSI, Bollinger Bands, and crossover signal columns."""
    out = df.copy()
    close = out["Close"]

    out["SMA"] = compute_sma(close, window=sma_window)
    out["EMA"] = compute_ema(close, span=ema_window)

    macd_df = compute_macd(close)
    out = out.join(macd_df)

    out["RSI"] = compute_rsi(close, window=rsi_window)
    bb_df = compute_bollinger_bands(close, window=bb_window)
    out = out.join(bb_df)

    # Crossover signals: +1 bullish crossover, -1 bearish crossover
    ema_above_sma = (out["EMA"] > out["SMA"]).astype(int)
    out["MA_Cross"] = ema_above_sma.diff().fillna(0).astype(int)

    macd_above_sig = (out["MACD"] > out["MACD_Signal"]).astype(int)
    out["MACD_Cross"] = macd_above_sig.diff().fillna(0).astype(int)
    return out
