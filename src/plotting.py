"""Multi-panel Matplotlib charts for price trends, volatility bands, and crossover signals."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def plot_technical_analysis(
    df: pd.DataFrame,
    symbol: str,
    save_path: str | Path | None = None,
    show: bool = False,
) -> None:
    """Plot Close + SMA/EMA + Bollinger Bands, MACD, and RSI in a stacked 3-panel figure."""
    fig, (ax_price, ax_macd, ax_rsi) = plt.subplots(
        3,
        1,
        figsize=(13, 9),
        sharex=True,
        gridspec_kw={"height_ratios": [2.2, 1.0, 1.0], "hspace": 0.18},
    )

    # Panel 1: Price, moving averages, Bollinger bands, and crossover markers
    ax_price.plot(df.index, df["Close"], label="Close", color="#1f4e79", linewidth=1.4)
    ax_price.plot(df.index, df["SMA"], label="SMA (20)", color="#c0392b", linewidth=1.1, alpha=0.85)
    ax_price.plot(df.index, df["EMA"], label="EMA (20)", color="#27ae60", linewidth=1.1, alpha=0.85)
    ax_price.fill_between(
        df.index,
        df["BB_Lower"],
        df["BB_Upper"],
        color="#85c1e9",
        alpha=0.18,
        label="Bollinger Bands (20, 2σ)",
    )

    buys = df[df["MACD_Cross"] == 1]
    sells = df[df["MACD_Cross"] == -1]
    if not buys.empty:
        ax_price.scatter(buys.index, buys["Close"], marker="^", color="#1e8449", s=55, zorder=5, label="MACD Bullish Cross")
    if not sells.empty:
        ax_price.scatter(sells.index, sells["Close"], marker="v", color="#922b21", s=55, zorder=5, label="MACD Bearish Cross")

    ax_price.set_title(f"{symbol} — Price, Moving Averages, Bollinger Bands & Crossover Signals")
    ax_price.set_ylabel("Price")
    ax_price.grid(True, linestyle="--", alpha=0.35)
    ax_price.legend(loc="upper left", ncol=3, fontsize=8)

    # Panel 2: MACD & Signal
    ax_macd.plot(df.index, df["MACD"], label="MACD (12, 26)", color="#2980b9", linewidth=1.2)
    ax_macd.plot(df.index, df["MACD_Signal"], label="Signal (9)", color="#d35400", linewidth=1.1)
    hist_colors = ["#27ae60" if v >= 0 else "#c0392b" for v in df["MACD_Hist"].fillna(0)]
    ax_macd.bar(df.index, df["MACD_Hist"], color=hist_colors, alpha=0.35, width=1.0)
    ax_macd.axhline(0, color="#7f8c8d", linewidth=0.8, linestyle="--")
    ax_macd.set_ylabel("MACD")
    ax_macd.grid(True, linestyle="--", alpha=0.35)
    ax_macd.legend(loc="upper left", fontsize=8)

    # Panel 3: RSI
    ax_rsi.plot(df.index, df["RSI"], label="RSI (14)", color="#6c3483", linewidth=1.2)
    ax_rsi.axhline(70, color="#c0392b", linestyle="--", linewidth=0.9, label="Overbought (70)")
    ax_rsi.axhline(30, color="#27ae60", linestyle="--", linewidth=0.9, label="Oversold (30)")
    ax_rsi.set_ylim(0, 100)
    ax_rsi.set_ylabel("RSI")
    ax_rsi.set_xlabel("Date")
    ax_rsi.grid(True, linestyle="--", alpha=0.35)
    ax_rsi.legend(loc="upper left", ncol=3, fontsize=8)

    if save_path is not None:
        out_path = Path(save_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=150, bbox_inches="tight")

    if show:
        plt.show()
    else:
        plt.close(fig)
