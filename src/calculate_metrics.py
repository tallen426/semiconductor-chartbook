#!/usr/bin/env python3
"""Calculate YoY growth metrics for semiconductor companies"""

import json
from pathlib import Path
from datetime import datetime

from companies import SEGMENTS

DATA_DIR = Path(__file__).parent.parent / "data"


def calculate_yoy_growth(current, prior):
    """Calculate year-over-year growth rate"""
    if prior is None or prior == 0 or current is None:
        return None
    return (current - prior) / abs(prior)


def get_prior_year_quarter(quarter_str):
    """Get the quarter string for the same quarter one year ago"""
    year, q = quarter_str.split("-")
    return f"{int(year) - 1}-{q}"


def calculate_company_metrics(company_data):
    """Calculate YoY growth metrics for a company"""
    quarters = company_data.get("quarters", [])

    # Build lookup dict
    quarter_lookup = {q["period"]: q for q in quarters}

    metrics = []
    for quarter in quarters:
        period = quarter["period"]
        prior_period = get_prior_year_quarter(period)

        current_revenue = quarter.get("revenue")
        current_inventory = quarter.get("inventory")

        prior_quarter = quarter_lookup.get(prior_period, {})
        prior_revenue = prior_quarter.get("revenue")
        prior_inventory = prior_quarter.get("inventory")

        revenue_growth = calculate_yoy_growth(current_revenue, prior_revenue)
        inventory_growth = calculate_yoy_growth(current_inventory, prior_inventory)

        metrics.append({
            "period": period,
            "revenue": current_revenue,
            "inventory": current_inventory,
            "revenue_yoy_growth": revenue_growth,
            "inventory_yoy_growth": inventory_growth,
        })

    return metrics


def calculate_segment_metrics(company_financials):
    """Calculate aggregate metrics by segment"""
    segment_data = {}

    for segment_name, companies in SEGMENTS.items():
        segment_quarters = {}

        for ticker in companies.keys():
            if ticker not in company_financials:
                continue

            company = company_financials[ticker]
            for quarter in company.get("quarters", []):
                period = quarter["period"]
                if period not in segment_quarters:
                    segment_quarters[period] = {
                        "revenue": 0,
                        "inventory": 0,
                        "companies": []
                    }

                if quarter.get("revenue"):
                    segment_quarters[period]["revenue"] += quarter["revenue"]
                if quarter.get("inventory"):
                    segment_quarters[period]["inventory"] += quarter["inventory"]
                segment_quarters[period]["companies"].append(ticker)

        # Calculate YoY growth for segment aggregates
        segment_metrics = []
        for period in sorted(segment_quarters.keys()):
            prior_period = get_prior_year_quarter(period)
            current = segment_quarters[period]
            prior = segment_quarters.get(prior_period, {})

            revenue_growth = calculate_yoy_growth(
                current["revenue"], prior.get("revenue")
            )
            inventory_growth = calculate_yoy_growth(
                current["inventory"], prior.get("inventory")
            )

            segment_metrics.append({
                "period": period,
                "revenue": current["revenue"],
                "inventory": current["inventory"],
                "revenue_yoy_growth": revenue_growth,
                "inventory_yoy_growth": inventory_growth,
                "companies_count": len(current["companies"]),
            })

        segment_data[segment_name] = segment_metrics

    return segment_data


def get_latest_metrics(metrics_list, min_quarters_back=0):
    """Get the latest metrics with valid growth rates"""
    valid_metrics = [
        m for m in metrics_list
        if m.get("revenue_yoy_growth") is not None
        and m.get("inventory_yoy_growth") is not None
    ]

    if not valid_metrics:
        return None

    # Sort by period descending and get the most recent
    valid_metrics.sort(key=lambda x: x["period"], reverse=True)

    if len(valid_metrics) > min_quarters_back:
        return valid_metrics[min_quarters_back]
    return valid_metrics[-1] if valid_metrics else None


def main():
    """Calculate metrics for all companies and segments"""
    # Load company financials
    financials_file = DATA_DIR / "processed" / "company_financials.json"

    if not financials_file.exists():
        print("Error: company_financials.json not found. Run fetch_sec_data.py first.")
        return

    with open(financials_file, "r") as f:
        company_financials = json.load(f)

    # Calculate company-level metrics
    company_metrics = {}
    for ticker, data in company_financials.items():
        metrics = calculate_company_metrics(data)
        company_metrics[ticker] = {
            "ticker": ticker,
            "company_name": data.get("company_name", ticker),
            "metrics": metrics,
            "latest": get_latest_metrics(metrics),
        }

    # Calculate segment-level metrics
    segment_metrics = calculate_segment_metrics(company_financials)
    segment_latest = {}
    for segment_name, metrics in segment_metrics.items():
        segment_latest[segment_name] = {
            "name": segment_name,
            "metrics": metrics,
            "latest": get_latest_metrics(metrics),
        }

    # Save results
    output = {
        "generated_at": datetime.now().isoformat(),
        "companies": company_metrics,
        "segments": segment_latest,
    }

    metrics_file = DATA_DIR / "processed" / "calculated_metrics.json"
    with open(metrics_file, "w") as f:
        json.dump(output, f, indent=2)

    print(f"Saved calculated metrics to {metrics_file}")

    # Print summary
    print("\n=== Segment Cycle Positioning ===")
    print(f"{'Segment':<25} {'Rev Growth':>12} {'Inv Growth':>12} {'Quadrant':<15}")
    print("-" * 70)

    for segment_name, data in segment_latest.items():
        latest = data.get("latest")
        if latest:
            rev_growth = latest.get("revenue_yoy_growth", 0) or 0
            inv_growth = latest.get("inventory_yoy_growth", 0) or 0

            # Determine quadrant
            if rev_growth > 0 and inv_growth > 0:
                quadrant = "EXPANSION"
            elif rev_growth > 0 and inv_growth <= 0:
                quadrant = "RECOVERY"
            elif rev_growth <= 0 and inv_growth > 0:
                quadrant = "WARNING"
            else:
                quadrant = "CORRECTION"

            print(f"{segment_name:<25} {rev_growth:>11.1%} {inv_growth:>11.1%} {quadrant:<15}")
        else:
            print(f"{segment_name:<25} {'N/A':>12} {'N/A':>12} {'N/A':<15}")

    return output


if __name__ == "__main__":
    main()
