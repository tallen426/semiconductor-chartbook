#!/usr/bin/env python3
"""Main script to generate the semiconductor cycle chartbook"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from fetch_sec_data import fetch_all_companies
from calculate_metrics import main as calculate_metrics
from generate_charts import main as generate_charts
from generate_html import generate_html


def main():
    print("=" * 60)
    print("SEMICONDUCTOR CYCLE CHARTBOOK GENERATOR")
    print("=" * 60)

    print("\n[1/4] Fetching SEC EDGAR data...")
    print("-" * 40)
    fetch_all_companies()

    print("\n[2/4] Calculating metrics...")
    print("-" * 40)
    calculate_metrics()

    print("\n[3/4] Generating charts...")
    print("-" * 40)
    generate_charts()

    print("\n[4/4] Assembling HTML chartbook...")
    print("-" * 40)
    output_path = generate_html()

    print("\n" + "=" * 60)
    print("COMPLETE!")
    print("=" * 60)
    print(f"\nOpen the chartbook at:")
    print(f"  file://{output_path}")


if __name__ == "__main__":
    main()
