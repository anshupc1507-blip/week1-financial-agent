"""Financial data tools backed by Yahoo Finance (yfinance)."""

from typing import Any
import yfinance as yf


def get_price(ticker: str) -> dict[str, Any]:
    """Return the latest available price and currency for a Yahoo Finance ticker."""
    stock = yf.Ticker(ticker)
    info = stock.info or {}
    price = info.get("currentPrice") or info.get("regularMarketPrice")

    if price is None:
        history = stock.history(period="5d")
        if not history.empty:
            price = float(history["Close"].dropna().iloc[-1])

    return {
        "ticker": ticker,
        "price": price,
        "currency": info.get("currency"),
    }


def get_ratios(ticker: str) -> dict[str, Any]:
    """
    Return valuation, profitability, and leverage ratios.

    Yahoo Finance's debtToEquity is commonly expressed as a percentage
    (for example, 40 means 40%), not as a decimal.
    """
    stock = yf.Ticker(ticker)
    info = stock.info or {}

    return {
        "ticker": ticker,
        "pe_ratio": info.get("trailingPE"),
        "profit_margin": info.get("profitMargins"),
        "debt_to_equity": info.get("debtToEquity"),
    }
