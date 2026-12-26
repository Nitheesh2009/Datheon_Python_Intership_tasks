"""Investment Portfolio Tracker: track holdings, gain/loss, and save a CSV summary."""
import csv
import logging
import math
import os
from datetime import datetime

try:
    import yfinance as yf  # optional: used for live prices
    logging.getLogger("yfinance").setLevel(logging.CRITICAL)
except ImportError:
    yf = None

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TICKER_FILE = os.path.join(BASE_DIR, "constituents.csv")
SUMMARY_FILE = os.path.join(BASE_DIR, "portfolio_summary.csv")


def load_tickers():
    """Return {symbol: company name} from the S&P 500 CSV, or {} if unavailable."""
    try:
        with open(TICKER_FILE, newline="", encoding="utf-8-sig") as file:
            return {row["Symbol"]: row["Security"] for row in csv.DictReader(file)}
    except (OSError, KeyError):
        print("Note: constituents.csv not found or invalid. Tickers will not be checked.")
        return {}


def ask_positive_number(prompt):
    while True:
        try:
            value = float(input(prompt).strip())
            if math.isfinite(value) and value > 0:
                return value
        except ValueError:
            pass
        print("  Please enter a number greater than 0.")


def get_live_price(ticker):
    """Latest closing price from Yahoo Finance, or None if it can't be fetched."""
    if yf is None:
        return None
    try:
        # Yahoo writes BRK.B as BRK-B
        history = yf.Ticker(ticker.replace(".", "-")).history(period="5d")
        closes = history["Close"].dropna()
        return float(closes.iloc[-1]) if not closes.empty else None
    except Exception:  # network errors, rate limits, changes on Yahoo's side
        return None


def collect_positions(tickers):
    """Build the portfolio dictionary: {ticker: {shares, invested}}."""
    portfolio = {}
    print("\nEnter your holdings. Press Enter on an empty ticker to finish.")

    while True:
        ticker = input("\nTicker (e.g. AAPL): ").strip().upper()
        if not ticker:
            return portfolio
        if tickers and ticker not in tickers:
            print("  Not found in the S&P 500 list. Try again.")
            continue
        if tickers:
            print(f"  Company: {tickers[ticker]}")

        buy_price = ask_positive_number("Buy price per share ($): ")
        shares = ask_positive_number("Quantity (shares): ")

        # Buying the same stock again adds to the existing holding
        position = portfolio.setdefault(ticker, {"shares": 0.0, "invested": 0.0})
        position["shares"] += shares
        position["invested"] += buy_price * shares
        print(f"  Added {ticker}.")


def build_report(portfolio, tickers):
    """Calculate value and gain/loss for every holding."""
    rows = []
    for ticker, position in portfolio.items():
        price = get_live_price(ticker)
        source = "Live"
        if price is None:
            print(f"\nCould not fetch a live price for {ticker}.")
            price = ask_positive_number(f"Enter current price of {ticker} ($): ")
            source = "Manual"

        shares = position["shares"]
        invested = position["invested"]
        value = shares * price
        gain = value - invested
        rows.append({
            "Ticker": ticker,
            "Company": tickers.get(ticker, "-"),
            "Shares": shares,
            "Avg Buy Price": invested / shares,
            "Current Price": price,
            "Invested": invested,
            "Current Value": value,
            "Gain/Loss": gain,
            "Gain/Loss %": gain / invested * 100,
            "Price Source": source,
        })
    return rows


def totals(rows):
    invested = sum(r["Invested"] for r in rows)
    value = sum(r["Current Value"] for r in rows)
    gain = value - invested
    return invested, value, gain, gain / invested * 100


def print_report(rows):
    line = "-" * 78
    print("\n" + line)
    print(f"{'TICKER':<8}{'SHARES':>9}{'AVG BUY':>11}{'PRICE':>11}"
          f"{'VALUE':>13}{'GAIN/LOSS':>15}{'%':>10}")
    print(line)
    for r in rows:
        print(f"{r['Ticker']:<8}{r['Shares']:>9g}{r['Avg Buy Price']:>11.2f}"
              f"{r['Current Price']:>11.2f}{r['Current Value']:>13.2f}"
              f"{r['Gain/Loss']:>+15.2f}{r['Gain/Loss %']:>+9.2f}%")
    print(line)
    invested, value, gain, percent = totals(rows)
    print(f"Total invested : ${invested:,.2f}")
    print(f"Current value  : ${value:,.2f}")
    print(f"Total gain/loss: ${gain:+,.2f} ({percent:+.2f}%)")


def save_report(rows):
    """Write the summary to CSV (replaces the previous summary)."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    fields = list(rows[0]) + ["Saved At"]
    money = {"Avg Buy Price", "Current Price", "Invested",
             "Current Value", "Gain/Loss", "Gain/Loss %"}
    invested, value, gain, percent = totals(rows)

    try:
        with open(SUMMARY_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            for r in rows:
                clean = {k: round(v, 2) if k in money else v for k, v in r.items()}
                writer.writerow({**clean, "Saved At": timestamp})
            writer.writerow({
                "Ticker": "TOTAL",
                "Invested": round(invested, 2),
                "Current Value": round(value, 2),
                "Gain/Loss": round(gain, 2),
                "Gain/Loss %": round(percent, 2),
                "Saved At": timestamp,
            })
        print(f"\nSummary saved to {SUMMARY_FILE}")
    except PermissionError:
        print("\nCould not save. Close portfolio_summary.csv in Excel and run again.")


def main():
    print("=== INVESTMENT PORTFOLIO TRACKER ===")
    tickers = load_tickers()
    try:
        portfolio = collect_positions(tickers)
        if not portfolio:
            print("No holdings entered. Nothing to save.")
            return
        rows = build_report(portfolio, tickers)
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.")
        return
    print_report(rows)
    save_report(rows)


if __name__ == "__main__":
    main()
