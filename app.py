#!/usr/bin/env python3
"""
Fetch the entire monthly Adjusted Close history for a given ticker
(and eliminate tz warnings when converting to month-start),
then output it to a CSV file.
"""

import yfinance as yf
import pandas as pd


def fetch_monthly_adj_close(ticker: str) -> pd.DataFrame:
    """
    Fetch max-period, 1‑month-interval history with auto_adjust=False.
    Removes any tz info, then converts dates to month-start without warnings.
    Returns a DataFrame with 'Date' and 'Adj Close'. Raises if no 'Adj Close'.
    """
    tk = yf.Ticker(ticker)
    hist = tk.history(period="max", interval="1mo", auto_adjust=False)

    if hist.empty:
        raise ValueError(f"No historical data at all for '{ticker}'")
    if "Adj Close" not in hist.columns:
        raise ValueError(
            f"'Adj Close' column not found for '{ticker}'. "
            "Try upgrading yfinance (pip install --upgrade yfinance)."
        )

    # isolate and reset index
    df = hist[["Adj Close"]].reset_index()

    # remove any timezone info, then snap to month-start
    df["Date"] = (
        df["Date"]
        .dt.tz_localize(None)  # drop tz if present
        .dt.to_period("M")  # convert to month period
        .dt.to_timestamp(how="start")  # back to timestamp (first of month)
    )

    return df


def main():
    ticker = input("Enter ticker symbol (e.g. AAPL, ^GSPC): ").strip().upper()
    if not ticker:
        print("No ticker provided. Exiting.")
        return

    try:
        print(f"Fetching monthly Adjusted Close for {ticker} …")
        df = fetch_monthly_adj_close(ticker)
    except Exception as e:
        print("Error:", e)
        return

    filename = f"{ticker}_monthly_adj_close.csv"
    df.to_csv(filename, index=False)
    print(f"✔ Saved {len(df)} rows to '{filename}'")


if __name__ == "__main__":
    main()
