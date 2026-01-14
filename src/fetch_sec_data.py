#!/usr/bin/env python3
"""Fetch financial data from SEC EDGAR API for semiconductor companies"""

import json
import os
import time
import requests
from datetime import datetime
from pathlib import Path

from companies import SEGMENTS, get_all_companies

# SEC EDGAR API settings
BASE_URL = "https://data.sec.gov/api/xbrl/companyfacts"
HEADERS = {
    "User-Agent": "SemiconductorChartbook/1.0 (semiconductor-research@example.com)"
}

# Data directory
DATA_DIR = Path(__file__).parent.parent / "data"
RAW_DIR = DATA_DIR / "raw"

# XBRL tags for financial metrics
REVENUE_TAGS = [
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "Revenues",
    "SalesRevenueNet",
    "RevenueFromContractWithCustomerIncludingAssessedTax",
]

INVENTORY_TAGS = [
    "InventoryNet",
    "Inventories",
]


def fetch_company_facts(cik, ticker):
    """Fetch all XBRL facts for a company from SEC EDGAR"""
    cik_padded = str(cik).zfill(10)
    url = f"{BASE_URL}/CIK{cik_padded}.json"

    cache_file = RAW_DIR / f"{ticker}_{cik}.json"

    # Check cache first
    if cache_file.exists():
        cache_age = time.time() - cache_file.stat().st_mtime
        # Use cache if less than 24 hours old
        if cache_age < 86400:
            print(f"  Using cached data for {ticker}")
            with open(cache_file, "r") as f:
                return json.load(f)

    print(f"  Fetching data for {ticker} (CIK: {cik})...")
    try:
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        data = response.json()

        # Cache the response
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        with open(cache_file, "w") as f:
            json.dump(data, f)

        # Rate limiting - SEC allows 10 requests per second
        time.sleep(0.15)
        return data
    except requests.exceptions.RequestException as e:
        print(f"  Error fetching {ticker}: {e}")
        return None


def extract_metric(facts, tags, units="USD"):
    """Extract metric values from SEC facts using multiple possible tags"""
    if not facts or "facts" not in facts:
        return []

    us_gaap = facts["facts"].get("us-gaap", {})

    for tag in tags:
        if tag in us_gaap:
            metric_data = us_gaap[tag]
            if "units" in metric_data and units in metric_data["units"]:
                return metric_data["units"][units]
    return []


def parse_quarterly_data(metric_values):
    """Parse metric values to extract quarterly data points"""
    quarterly_data = {}

    for item in metric_values:
        # We want quarterly data (10-Q) or annual (10-K)
        form = item.get("form", "")
        if form not in ["10-Q", "10-K"]:
            continue

        end_date = item.get("end", "")
        start_date = item.get("start", "")
        value = item.get("val")

        if not end_date or value is None:
            continue

        # Parse dates
        try:
            end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        except ValueError:
            continue

        # Calculate period length to identify quarterly vs annual
        if start_date:
            try:
                start_dt = datetime.strptime(start_date, "%Y-%m-%d")
                days = (end_dt - start_dt).days
            except ValueError:
                days = 0
        else:
            days = 0

        # For revenue (income statement), we want quarterly periods (80-100 days)
        # For inventory (balance sheet), we want point-in-time values

        # Create quarter key
        year = end_dt.year
        month = end_dt.month
        if month <= 3:
            quarter = "Q1"
        elif month <= 6:
            quarter = "Q2"
        elif month <= 9:
            quarter = "Q3"
        else:
            quarter = "Q4"

        quarter_key = f"{year}-{quarter}"

        # For income statement items (revenue), prefer quarterly filings
        # For balance sheet items (inventory), any filing works
        if days > 0:  # Income statement item
            # Only use if it's roughly quarterly (80-100 days) or we don't have data
            if 80 <= days <= 100 or quarter_key not in quarterly_data:
                if quarter_key not in quarterly_data or 80 <= days <= 100:
                    quarterly_data[quarter_key] = {
                        "value": value,
                        "end_date": end_date,
                        "days": days,
                        "form": form
                    }
        else:  # Balance sheet item (point in time)
            quarterly_data[quarter_key] = {
                "value": value,
                "end_date": end_date,
                "days": days,
                "form": form
            }

    return quarterly_data


def process_company_data(ticker, cik):
    """Process SEC data for a single company"""
    facts = fetch_company_facts(cik, ticker)
    if not facts:
        return None

    # Extract revenue and inventory
    revenue_values = extract_metric(facts, REVENUE_TAGS)
    inventory_values = extract_metric(facts, INVENTORY_TAGS)

    revenue_quarterly = parse_quarterly_data(revenue_values)
    inventory_quarterly = parse_quarterly_data(inventory_values)

    # Combine into unified structure
    all_quarters = set(revenue_quarterly.keys()) | set(inventory_quarterly.keys())

    quarters = []
    for q in sorted(all_quarters):
        quarter_data = {"period": q}

        if q in revenue_quarterly:
            quarter_data["revenue"] = revenue_quarterly[q]["value"]
            quarter_data["revenue_end_date"] = revenue_quarterly[q]["end_date"]

        if q in inventory_quarterly:
            quarter_data["inventory"] = inventory_quarterly[q]["value"]
            quarter_data["inventory_end_date"] = inventory_quarterly[q]["end_date"]

        quarters.append(quarter_data)

    return {
        "ticker": ticker,
        "cik": cik,
        "company_name": facts.get("entityName", ticker),
        "quarters": quarters,
        "fetched_at": datetime.now().isoformat()
    }


def fetch_all_companies():
    """Fetch data for all semiconductor companies"""
    all_companies = get_all_companies()
    results = {}

    print(f"Fetching data for {len(all_companies)} companies...")

    for ticker, cik in all_companies.items():
        data = process_company_data(ticker, cik)
        if data:
            results[ticker] = data
        else:
            print(f"  Warning: No data for {ticker}")

    # Save processed data
    processed_dir = DATA_DIR / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    output_file = processed_dir / "company_financials.json"
    with open(output_file, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\nSaved data for {len(results)} companies to {output_file}")
    return results


if __name__ == "__main__":
    fetch_all_companies()
