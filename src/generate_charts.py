#!/usr/bin/env python3
"""Generate semiconductor cycle chartbook visualizations"""

import json
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import numpy as np

from companies import SEGMENTS

DATA_DIR = Path(__file__).parent.parent / "data"
CHARTS_DIR = Path(__file__).parent.parent / "charts"

# Color scheme
COLORS = {
    "primary": "#F5A623",
    "secondary": "#D4880F",
    "accent": "#FFD700",
    "positive": "#00C853",
    "negative": "#FF5252",
    "neutral": "#888888",
    "background": "#1a1a1a",
    "grid": "#333333",
    "text": "#ffffff",
    "text_secondary": "#888888",
}

QUADRANT_COLORS = {
    "warning": "#FF6B6B",
    "expansion": "#4ECB71",
    "correction": "#6B8BFF",
    "recovery": "#FFE66D",
}

SEGMENT_COLORS = {
    "AI Compute (Fabless)": "#FF6B6B",
    "AI Networking": "#4ECDC4",
    "AI Optics": "#45B7D1",
    "Memory": "#96CEB4",
    "Semicap Equipment": "#FFEAA7",
    "Foundry": "#DDA0DD",
    "Analog/Mixed Signal": "#F39C12",
    "Mobile/RF": "#E74C3C",
}


def setup_dark_style():
    """Configure matplotlib for dark theme"""
    plt.style.use("dark_background")
    plt.rcParams.update({
        "figure.facecolor": COLORS["background"],
        "axes.facecolor": COLORS["background"],
        "axes.edgecolor": COLORS["grid"],
        "axes.labelcolor": COLORS["text"],
        "text.color": COLORS["text"],
        "xtick.color": COLORS["text_secondary"],
        "ytick.color": COLORS["text_secondary"],
        "grid.color": COLORS["grid"],
        "grid.alpha": 0.3,
        "font.family": "sans-serif",
        "font.size": 10,
    })


def add_quadrant_background(ax, xlim, ylim):
    """Add colored quadrant backgrounds to chart"""
    # Warning (top-left): revenue < 0, inventory > 0
    ax.fill_between(
        [xlim[0], 0], 0, ylim[1],
        color=QUADRANT_COLORS["warning"], alpha=0.1
    )
    # Expansion (top-right): revenue > 0, inventory > 0
    ax.fill_between(
        [0, xlim[1]], 0, ylim[1],
        color=QUADRANT_COLORS["expansion"], alpha=0.1
    )
    # Correction (bottom-left): revenue < 0, inventory < 0
    ax.fill_between(
        [xlim[0], 0], ylim[0], 0,
        color=QUADRANT_COLORS["correction"], alpha=0.1
    )
    # Recovery (bottom-right): revenue > 0, inventory < 0
    ax.fill_between(
        [0, xlim[1]], ylim[0], 0,
        color=QUADRANT_COLORS["recovery"], alpha=0.1
    )


def add_quadrant_labels(ax, xlim, ylim):
    """Add quadrant labels to chart"""
    offset_x = (xlim[1] - xlim[0]) * 0.05
    offset_y = (ylim[1] - ylim[0]) * 0.05

    ax.text(
        xlim[0] + offset_x, ylim[1] - offset_y,
        "WARNING", fontsize=11, fontweight="bold",
        color=QUADRANT_COLORS["warning"], alpha=0.8,
        verticalalignment="top"
    )
    ax.text(
        xlim[1] - offset_x, ylim[1] - offset_y,
        "EXPANSION", fontsize=11, fontweight="bold",
        color=QUADRANT_COLORS["expansion"], alpha=0.8,
        horizontalalignment="right", verticalalignment="top"
    )
    ax.text(
        xlim[0] + offset_x, ylim[0] + offset_y,
        "CORRECTION", fontsize=11, fontweight="bold",
        color=QUADRANT_COLORS["correction"], alpha=0.8,
        verticalalignment="bottom"
    )
    ax.text(
        xlim[1] - offset_x, ylim[0] + offset_y,
        "RECOVERY", fontsize=11, fontweight="bold",
        color=QUADRANT_COLORS["recovery"], alpha=0.8,
        horizontalalignment="right", verticalalignment="bottom"
    )


def generate_segment_cycle_chart(segment_data):
    """Generate the main segment cycle positioning chart"""
    setup_dark_style()

    fig, ax = plt.subplots(figsize=(14, 10))

    # Collect data points
    points = []
    for segment_name, data in segment_data.items():
        latest = data.get("latest")
        if latest and latest.get("revenue_yoy_growth") is not None:
            points.append({
                "name": segment_name,
                "x": latest["revenue_yoy_growth"] * 100,
                "y": latest["inventory_yoy_growth"] * 100 if latest.get("inventory_yoy_growth") else 0,
            })

    if not points:
        print("No segment data available for chart")
        return

    # Determine axis limits
    x_vals = [p["x"] for p in points]
    y_vals = [p["y"] for p in points]

    x_margin = max(abs(min(x_vals)), abs(max(x_vals))) * 0.3 + 10
    y_margin = max(abs(min(y_vals)), abs(max(y_vals))) * 0.3 + 10

    xlim = (-x_margin, x_margin)
    ylim = (-y_margin, y_margin)

    ax.set_xlim(xlim)
    ax.set_ylim(ylim)

    # Add quadrant backgrounds and labels
    add_quadrant_background(ax, xlim, ylim)
    add_quadrant_labels(ax, xlim, ylim)

    # Add crosshairs at origin
    ax.axhline(y=0, color=COLORS["grid"], linewidth=1.5, linestyle="-")
    ax.axvline(x=0, color=COLORS["grid"], linewidth=1.5, linestyle="-")

    # Plot segments as labeled boxes
    for point in points:
        color = SEGMENT_COLORS.get(point["name"], COLORS["primary"])

        # Draw box with segment name
        bbox = dict(
            boxstyle="round,pad=0.4",
            facecolor=color,
            edgecolor=color,
            alpha=0.8
        )
        ax.text(
            point["x"], point["y"],
            point["name"].replace(" ", "\n"),
            fontsize=9, fontweight="bold",
            color=COLORS["background"],
            horizontalalignment="center",
            verticalalignment="center",
            bbox=bbox
        )

    # Labels and title
    ax.set_xlabel("Revenue Growth YoY (%)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Inventory Growth YoY (%)", fontsize=12, fontweight="bold")
    ax.set_title(
        "Semiconductor Segment Cycle Positioning",
        fontsize=16, fontweight="bold", pad=20
    )

    # Add grid
    ax.grid(True, alpha=0.2)

    # Add source
    ax.text(
        0.99, 0.01,
        "Source: SEC EDGAR XBRL Data",
        transform=ax.transAxes,
        fontsize=8, color=COLORS["text_secondary"],
        horizontalalignment="right", verticalalignment="bottom"
    )

    # Save chart
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    output_path = CHARTS_DIR / "segment_cycle_positioning.png"
    fig.savefig(output_path, dpi=150, bbox_inches="tight", facecolor=COLORS["background"])
    plt.close(fig)
    print(f"Saved: {output_path}")


def generate_segment_progression_chart(segment_name, metrics, tickers):
    """Generate time-series quadrant chart for a single segment"""
    setup_dark_style()

    fig, ax = plt.subplots(figsize=(12, 9))

    # Filter to metrics with valid growth rates
    valid_metrics = [
        m for m in metrics
        if m.get("revenue_yoy_growth") is not None
        and m.get("inventory_yoy_growth") is not None
    ]

    if len(valid_metrics) < 2:
        plt.close(fig)
        return

    # Sort by period
    valid_metrics.sort(key=lambda x: x["period"])

    # Get only recent quarters (last 12)
    valid_metrics = valid_metrics[-12:]

    x_vals = [m["revenue_yoy_growth"] * 100 for m in valid_metrics]
    y_vals = [m["inventory_yoy_growth"] * 100 for m in valid_metrics]
    periods = [m["period"] for m in valid_metrics]

    # Determine axis limits
    x_margin = max(abs(min(x_vals)), abs(max(x_vals))) * 0.3 + 15
    y_margin = max(abs(min(y_vals)), abs(max(y_vals))) * 0.3 + 15

    xlim = (-x_margin, x_margin)
    ylim = (-y_margin, y_margin)

    ax.set_xlim(xlim)
    ax.set_ylim(ylim)

    # Add quadrant backgrounds and labels
    add_quadrant_background(ax, xlim, ylim)
    add_quadrant_labels(ax, xlim, ylim)

    # Add crosshairs
    ax.axhline(y=0, color=COLORS["grid"], linewidth=1.5, linestyle="-")
    ax.axvline(x=0, color=COLORS["grid"], linewidth=1.5, linestyle="-")

    # Plot progression line
    color = SEGMENT_COLORS.get(segment_name, COLORS["primary"])
    ax.plot(x_vals, y_vals, color=color, linewidth=2, alpha=0.7, marker="o", markersize=6)

    # Mark start point
    ax.scatter([x_vals[0]], [y_vals[0]], color=COLORS["text"], s=100, zorder=5, marker="o")
    ax.annotate(
        f"Start\n{periods[0]}",
        (x_vals[0], y_vals[0]),
        xytext=(10, 10), textcoords="offset points",
        fontsize=8, color=COLORS["text"]
    )

    # Mark current position with star
    ax.scatter([x_vals[-1]], [y_vals[-1]], color=COLORS["accent"], s=200, zorder=5, marker="*")
    ax.annotate(
        f"Current\n{periods[-1]}",
        (x_vals[-1], y_vals[-1]),
        xytext=(10, -20), textcoords="offset points",
        fontsize=8, color=COLORS["accent"], fontweight="bold"
    )

    # Labels and title
    ax.set_xlabel("Revenue Growth YoY (%)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Inventory Growth YoY (%)", fontsize=12, fontweight="bold")
    ax.set_title(
        f"{segment_name} - Cycle Progression",
        fontsize=14, fontweight="bold", pad=15
    )

    # Add companies list
    companies_str = "Companies: " + ", ".join(tickers)
    ax.text(
        0.5, 0.02,
        companies_str,
        transform=ax.transAxes,
        fontsize=9, color=COLORS["text_secondary"],
        horizontalalignment="center"
    )

    # Add grid
    ax.grid(True, alpha=0.2)

    # Add source
    ax.text(
        0.99, 0.01,
        "Source: SEC EDGAR",
        transform=ax.transAxes,
        fontsize=8, color=COLORS["text_secondary"],
        horizontalalignment="right", verticalalignment="bottom"
    )

    # Save chart
    safe_name = segment_name.lower().replace(" ", "_").replace("/", "_").replace("(", "").replace(")", "")
    output_path = CHARTS_DIR / f"{safe_name}_cycle_progression.png"
    fig.savefig(output_path, dpi=150, bbox_inches="tight", facecolor=COLORS["background"])
    plt.close(fig)
    print(f"Saved: {output_path}")


def generate_performance_bar_chart(company_metrics):
    """Generate YTD performance bar chart (using revenue growth as proxy)"""
    setup_dark_style()

    fig, ax = plt.subplots(figsize=(14, 10))

    # Collect latest revenue growth for each company
    data = []
    for ticker, info in company_metrics.items():
        latest = info.get("latest")
        if latest and latest.get("revenue_yoy_growth") is not None:
            data.append({
                "ticker": ticker,
                "growth": latest["revenue_yoy_growth"] * 100
            })

    if not data:
        plt.close(fig)
        return

    # Sort by growth
    data.sort(key=lambda x: x["growth"], reverse=True)

    tickers = [d["ticker"] for d in data]
    growths = [d["growth"] for d in data]

    # Calculate median
    median_growth = np.median(growths)

    # Create horizontal bar chart
    y_pos = np.arange(len(tickers))
    colors = [COLORS["positive"] if g > 0 else COLORS["negative"] for g in growths]

    bars = ax.barh(y_pos, growths, color=colors, alpha=0.8)

    # Add median line
    ax.axvline(x=median_growth, color=COLORS["accent"], linestyle="--", linewidth=2)
    ax.text(
        median_growth, len(tickers) - 0.5,
        f"Median: {median_growth:.1f}%",
        color=COLORS["accent"], fontsize=10, fontweight="bold",
        verticalalignment="bottom"
    )

    # Labels
    ax.set_yticks(y_pos)
    ax.set_yticklabels(tickers, fontsize=9)
    ax.set_xlabel("Revenue Growth YoY (%)", fontsize=12, fontweight="bold")
    ax.set_title(
        "Semiconductor Company Revenue Growth",
        fontsize=14, fontweight="bold", pad=15
    )

    # Add value labels
    for i, (bar, growth) in enumerate(zip(bars, growths)):
        width = bar.get_width()
        ax.text(
            width + 1 if width > 0 else width - 1,
            bar.get_y() + bar.get_height() / 2,
            f"{growth:.1f}%",
            va="center", ha="left" if width > 0 else "right",
            fontsize=8, color=COLORS["text_secondary"]
        )

    ax.grid(True, axis="x", alpha=0.2)

    # Add source
    ax.text(
        0.99, 0.01,
        "Source: SEC EDGAR XBRL Data",
        transform=ax.transAxes,
        fontsize=8, color=COLORS["text_secondary"],
        horizontalalignment="right"
    )

    # Save chart
    output_path = CHARTS_DIR / "performance_bar_chart.png"
    fig.savefig(output_path, dpi=150, bbox_inches="tight", facecolor=COLORS["background"])
    plt.close(fig)
    print(f"Saved: {output_path}")


def generate_valuation_vs_performance(company_metrics):
    """Generate quadrant chart of valuation vs performance"""
    setup_dark_style()

    fig, ax = plt.subplots(figsize=(12, 9))

    # Using revenue growth as performance proxy, inventory/revenue ratio as valuation proxy
    data = []
    for ticker, info in company_metrics.items():
        latest = info.get("latest")
        if latest:
            rev_growth = latest.get("revenue_yoy_growth")
            inv_growth = latest.get("inventory_yoy_growth")
            revenue = latest.get("revenue")
            inventory = latest.get("inventory")

            if rev_growth is not None and revenue and inventory:
                # Inventory/Revenue ratio as simple valuation metric
                inv_ratio = (inventory / revenue) * 100
                data.append({
                    "ticker": ticker,
                    "performance": rev_growth * 100,
                    "inv_ratio": inv_ratio
                })

    if not data:
        plt.close(fig)
        return

    # Calculate medians for quadrant lines
    perf_median = np.median([d["performance"] for d in data])
    ratio_median = np.median([d["inv_ratio"] for d in data])

    # Set axis limits
    perf_vals = [d["performance"] for d in data]
    ratio_vals = [d["inv_ratio"] for d in data]

    xlim = (min(perf_vals) - 10, max(perf_vals) + 10)
    ylim = (0, max(ratio_vals) * 1.2)

    ax.set_xlim(xlim)
    ax.set_ylim(ylim)

    # Add quadrant lines at medians
    ax.axhline(y=ratio_median, color=COLORS["grid"], linewidth=1.5, linestyle="--")
    ax.axvline(x=perf_median, color=COLORS["grid"], linewidth=1.5, linestyle="--")

    # Add quadrant labels
    ax.text(xlim[0] + 5, ylim[1] - 2, "High Inv. & Underperforming",
            fontsize=9, color=COLORS["negative"], alpha=0.7)
    ax.text(xlim[1] - 5, ylim[1] - 2, "High Inv. & Outperforming",
            fontsize=9, color=COLORS["text_secondary"], alpha=0.7, ha="right")
    ax.text(xlim[0] + 5, ylim[0] + 2, "Low Inv. & Underperforming",
            fontsize=9, color=COLORS["text_secondary"], alpha=0.7)
    ax.text(xlim[1] - 5, ylim[0] + 2, "Low Inv. & Outperforming",
            fontsize=9, color=COLORS["positive"], alpha=0.7, ha="right")

    # Plot companies
    for d in data:
        color = COLORS["positive"] if d["performance"] > perf_median else COLORS["neutral"]
        ax.scatter(d["performance"], d["inv_ratio"], color=color, s=80, alpha=0.8)
        ax.annotate(
            d["ticker"],
            (d["performance"], d["inv_ratio"]),
            xytext=(5, 5), textcoords="offset points",
            fontsize=8, color=COLORS["text"]
        )

    ax.set_xlabel("Revenue Growth YoY (%)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Inventory / Revenue Ratio (%)", fontsize=12, fontweight="bold")
    ax.set_title(
        "Semiconductor Valuation vs Performance",
        fontsize=14, fontweight="bold", pad=15
    )

    ax.grid(True, alpha=0.2)

    # Save chart
    output_path = CHARTS_DIR / "valuation_vs_performance.png"
    fig.savefig(output_path, dpi=150, bbox_inches="tight", facecolor=COLORS["background"])
    plt.close(fig)
    print(f"Saved: {output_path}")


def main():
    """Generate all chartbook visualizations"""
    # Load calculated metrics
    metrics_file = DATA_DIR / "processed" / "calculated_metrics.json"

    if not metrics_file.exists():
        print("Error: calculated_metrics.json not found. Run calculate_metrics.py first.")
        return

    with open(metrics_file, "r") as f:
        data = json.load(f)

    company_metrics = data.get("companies", {})
    segment_metrics = data.get("segments", {})

    CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    print("Generating charts...")

    # 1. Main segment cycle positioning chart
    generate_segment_cycle_chart(segment_metrics)

    # 2. Individual segment progression charts
    for segment_name, segment_data in segment_metrics.items():
        tickers = list(SEGMENTS.get(segment_name, {}).keys())
        generate_segment_progression_chart(
            segment_name,
            segment_data.get("metrics", []),
            tickers
        )

    # 3. Performance bar chart
    generate_performance_bar_chart(company_metrics)

    # 4. Valuation vs Performance quadrant
    generate_valuation_vs_performance(company_metrics)

    print(f"\nAll charts saved to: {CHARTS_DIR}")


if __name__ == "__main__":
    main()
