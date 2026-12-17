# Stock Market Technical Analysis Tool

Python pipeline for fetching and cleaning equity OHLCV time series, computing trend/momentum/volatility indicators, and plotting multi-panel Matplotlib charts to inspect crossover signals.

## Indicators implemented

* **SMA (Simple Moving Average)** — rolling closing-price baseline (`20`-day default)
* **EMA (Exponential Moving Average)** — exponentially weighted moving average for faster trend response
* **MACD (Moving Average Convergence Divergence)** — `12`/`26` EMA spread, `9`-period signal line, histogram, and bullish/bearish crossover detection
* **RSI (Relative Strength Index)** — `14`-period momentum oscillator with `30` / `70` oversold/overbought thresholds
* **Bollinger Bands** — `20`-period middle SMA with ±`2σ` volatility envelopes

## Project structure

```
├── src/
│   ├── data_pipeline.py   yfinance ingestion, index normalization, missing-value cleanup
│   ├── indicators.py      SMA, EMA, MACD, RSI, Bollinger Bands, crossover signals
│   ├── plotting.py        3-panel Matplotlib chart (price/bands + signals, MACD, RSI)
│   └── analyze_stock.py   CLI runner
├── notebooks/
│   └── stock_technical_analysis.ipynb   step-by-step indicator exploration (IOC.NS)
├── requirements.txt
└── LICENSE
```

## Setup and usage

```bash
git clone https://github.com/AmanSharma712-cloud/stock-market-technical-analysis.git
cd stock-market-technical-analysis
python -m venv .venv
# activate: .venv\Scripts\activate (Windows) or source .venv/bin/activate (Linux/macOS)
pip install -r requirements.txt
```

Run the analysis CLI for any ticker supported by Yahoo Finance:

```bash
python src/analyze_stock.py --symbol IOC.NS --start 2023-01-01 --end 2024-01-01
```

This prints the latest indicator summary, counts bullish/bearish MACD crossovers across the window, and saves a 3-panel chart under `charts/`. Pass `--show` to open the Matplotlib window interactively, or open `notebooks/stock_technical_analysis.ipynb` to step through the formulas and individual plots.
