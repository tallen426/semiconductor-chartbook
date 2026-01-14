#!/usr/bin/env python3
"""Generate interactive HTML chartbook"""

import json
from pathlib import Path
from datetime import datetime
import base64

DATA_DIR = Path(__file__).parent.parent / "data"
CHARTS_DIR = Path(__file__).parent.parent / "charts"
OUTPUT_DIR = Path(__file__).parent.parent / "output"

SEGMENT_DESCRIPTIONS = {
    "AI Compute (Fabless)": "GPU and AI accelerator designers (NVDA, AMD, AVGO, MRVL)",
    "AI Networking": "Data center networking and connectivity (ANET, CRDO, ALAB, SMTC, MTSI)",
    "AI Optics": "Optical components and transceivers (LITE, COHR, FN)",
    "Memory": "DRAM and NAND memory manufacturers (MU, WDC, STX)",
    "Semicap Equipment": "Semiconductor manufacturing equipment (LRCX, KLAC, AMAT, ASML, TER)",
    "Foundry": "Contract chip manufacturing (TSM, GFS, TSEM, AMKR)",
    "Analog/Mixed Signal": "Analog and power management ICs (TXN, ADI, ON, NXPI, MCHP, MPWR)",
    "Mobile/RF": "Mobile and RF semiconductors (QCOM, SWKS, QRVO)",
}


def embed_image(image_path):
    """Convert image to base64 for embedding in HTML"""
    if not image_path.exists():
        return ""
    with open(image_path, "rb") as f:
        data = base64.b64encode(f.read()).decode()
    return f"data:image/png;base64,{data}"


def generate_html():
    """Generate the complete HTML chartbook"""
    # Load metrics data
    metrics_file = DATA_DIR / "processed" / "calculated_metrics.json"
    if not metrics_file.exists():
        print("Error: calculated_metrics.json not found")
        return

    with open(metrics_file, "r") as f:
        metrics_data = json.load(f)

    segment_data = metrics_data.get("segments", {})
    company_data = metrics_data.get("companies", {})

    # Generate segment summary table
    segment_rows = ""
    for segment_name, data in segment_data.items():
        latest = data.get("latest") or {}
        rev_growth = latest.get("revenue_yoy_growth") if latest else None
        inv_growth = latest.get("inventory_yoy_growth") if latest else None

        if rev_growth is not None:
            rev_str = f"{rev_growth * 100:.1f}%"
            inv_str = f"{inv_growth * 100:.1f}%" if inv_growth else "N/A"

            # Determine quadrant
            if rev_growth > 0 and (inv_growth or 0) > 0:
                quadrant = "EXPANSION"
                quad_color = "#4ECB71"
            elif rev_growth > 0:
                quadrant = "RECOVERY"
                quad_color = "#FFE66D"
            elif (inv_growth or 0) > 0:
                quadrant = "WARNING"
                quad_color = "#FF6B6B"
            else:
                quadrant = "CORRECTION"
                quad_color = "#6B8BFF"
        else:
            rev_str = "N/A"
            inv_str = "N/A"
            quadrant = "N/A"
            quad_color = "#888"

        segment_rows += f"""
        <tr>
            <td><strong>{segment_name}</strong><br><small style="color:#888">{SEGMENT_DESCRIPTIONS.get(segment_name, "")}</small></td>
            <td style="text-align:right">{rev_str}</td>
            <td style="text-align:right">{inv_str}</td>
            <td style="text-align:center"><span style="color:{quad_color};font-weight:bold">{quadrant}</span></td>
        </tr>
        """

    # Generate company summary table
    company_rows = ""
    companies_list = []
    for ticker, data in company_data.items():
        latest = data.get("latest", {})
        if latest:
            companies_list.append({
                "ticker": ticker,
                "name": data.get("company_name", ticker),
                "rev_growth": latest.get("revenue_yoy_growth"),
                "inv_growth": latest.get("inventory_yoy_growth"),
            })

    # Sort by revenue growth
    companies_list.sort(key=lambda x: x.get("rev_growth") or -999, reverse=True)

    for c in companies_list:
        rev_str = f"{c['rev_growth'] * 100:.1f}%" if c['rev_growth'] else "N/A"
        inv_str = f"{c['inv_growth'] * 100:.1f}%" if c['inv_growth'] else "N/A"
        rev_color = "#4ECB71" if (c['rev_growth'] or 0) > 0 else "#FF6B6B"
        company_rows += f"""
        <tr>
            <td><strong>{c['ticker']}</strong></td>
            <td style="color:#888">{c['name'][:30]}</td>
            <td style="text-align:right;color:{rev_color}">{rev_str}</td>
            <td style="text-align:right">{inv_str}</td>
        </tr>
        """

    # Embed main chart
    main_chart = embed_image(CHARTS_DIR / "segment_cycle_positioning.png")
    perf_chart = embed_image(CHARTS_DIR / "performance_bar_chart.png")
    val_perf_chart = embed_image(CHARTS_DIR / "valuation_vs_performance.png")

    # Generate segment chart gallery
    segment_charts = ""
    for segment_name in segment_data.keys():
        safe_name = segment_name.lower().replace(" ", "_").replace("/", "_").replace("(", "").replace(")", "")
        chart_path = CHARTS_DIR / f"{safe_name}_cycle_progression.png"
        if chart_path.exists():
            chart_data = embed_image(chart_path)
            segment_charts += f"""
            <div class="chart-item">
                <h3>{segment_name}</h3>
                <img src="{chart_data}" alt="{segment_name} cycle progression">
            </div>
            """

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Semiconductor Cycle Chartbook</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            background: #0d0d0d;
            color: #ffffff;
            line-height: 1.6;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }}
        header {{
            text-align: center;
            padding: 40px 20px;
            border-bottom: 1px solid #333;
            margin-bottom: 40px;
        }}
        h1 {{
            font-size: 2.5rem;
            margin-bottom: 10px;
            color: #F5A623;
        }}
        h2 {{
            font-size: 1.5rem;
            color: #F5A623;
            margin: 30px 0 20px;
            padding-bottom: 10px;
            border-bottom: 1px solid #333;
        }}
        h3 {{
            font-size: 1.2rem;
            color: #fff;
            margin-bottom: 15px;
        }}
        .subtitle {{
            color: #888;
            font-size: 1.1rem;
        }}
        .generated-date {{
            color: #666;
            font-size: 0.9rem;
            margin-top: 10px;
        }}
        .main-chart {{
            text-align: center;
            margin: 30px 0;
        }}
        .main-chart img {{
            max-width: 100%;
            border-radius: 8px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.3);
        }}
        .chart-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
            gap: 30px;
            margin: 30px 0;
        }}
        .chart-item {{
            background: #1a1a1a;
            border-radius: 8px;
            padding: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2);
        }}
        .chart-item img {{
            width: 100%;
            border-radius: 4px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            background: #1a1a1a;
            border-radius: 8px;
            overflow: hidden;
        }}
        th, td {{
            padding: 12px 15px;
            text-align: left;
            border-bottom: 1px solid #333;
        }}
        th {{
            background: #252525;
            color: #F5A623;
            font-weight: 600;
            text-transform: uppercase;
            font-size: 0.85rem;
        }}
        tr:hover {{
            background: #252525;
        }}
        .quadrant-guide {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 15px;
            margin: 20px 0;
        }}
        .quadrant {{
            padding: 15px;
            border-radius: 8px;
            background: #1a1a1a;
        }}
        .quadrant.warning {{ border-left: 4px solid #FF6B6B; }}
        .quadrant.expansion {{ border-left: 4px solid #4ECB71; }}
        .quadrant.correction {{ border-left: 4px solid #6B8BFF; }}
        .quadrant.recovery {{ border-left: 4px solid #FFE66D; }}
        .quadrant h4 {{
            margin-bottom: 5px;
        }}
        .quadrant p {{
            color: #888;
            font-size: 0.9rem;
        }}
        .methodology {{
            background: #1a1a1a;
            padding: 25px;
            border-radius: 8px;
            margin: 30px 0;
        }}
        .methodology h3 {{
            color: #F5A623;
            margin-bottom: 15px;
        }}
        .methodology p {{
            color: #ccc;
            margin-bottom: 10px;
        }}
        footer {{
            text-align: center;
            padding: 30px;
            color: #666;
            border-top: 1px solid #333;
            margin-top: 50px;
        }}
        nav {{
            position: sticky;
            top: 0;
            background: #0d0d0d;
            padding: 15px 0;
            border-bottom: 1px solid #333;
            z-index: 100;
        }}
        nav ul {{
            display: flex;
            justify-content: center;
            gap: 30px;
            list-style: none;
        }}
        nav a {{
            color: #888;
            text-decoration: none;
            font-weight: 500;
            transition: color 0.2s;
        }}
        nav a:hover {{
            color: #F5A623;
        }}
    </style>
</head>
<body>
    <nav>
        <ul>
            <li><a href="#overview">Overview</a></li>
            <li><a href="#segments">Segments</a></li>
            <li><a href="#companies">Companies</a></li>
            <li><a href="#progression">Progression</a></li>
            <li><a href="#methodology">Methodology</a></li>
        </ul>
    </nav>

    <div class="container">
        <header>
            <h1>Semiconductor Cycle Chartbook</h1>
            <p class="subtitle">Tracking inventory and revenue cycles across semiconductor segments</p>
            <p class="generated-date">Generated: {datetime.now().strftime("%B %d, %Y")}</p>
        </header>

        <section id="overview">
            <h2>Cycle Positioning Overview</h2>
            <p style="color:#ccc;margin-bottom:20px">
                This chartbook analyzes the semiconductor industry cycle by tracking the relationship between
                revenue growth and inventory levels. Companies and segments move through four distinct phases.
            </p>

            <div class="quadrant-guide">
                <div class="quadrant recovery">
                    <h4 style="color:#FFE66D">RECOVERY</h4>
                    <p>Revenue growing, inventory drawing down. Best buying opportunity - demand returning while excess inventory depletes.</p>
                </div>
                <div class="quadrant expansion">
                    <h4 style="color:#4ECB71">EXPANSION</h4>
                    <p>Revenue growing, inventory building. Growth phase - companies building inventory to meet demand.</p>
                </div>
                <div class="quadrant warning">
                    <h4 style="color:#FF6B6B">WARNING</h4>
                    <p>Revenue declining, inventory building. Danger zone - demand falling but inventory still rising.</p>
                </div>
                <div class="quadrant correction">
                    <h4 style="color:#6B8BFF">CORRECTION</h4>
                    <p>Revenue declining, inventory drawing. Painful phase - companies cutting inventory as demand falls.</p>
                </div>
            </div>

            <div class="main-chart">
                {"<img src='" + main_chart + "' alt='Segment Cycle Positioning'>" if main_chart else "<p>Chart not available</p>"}
            </div>
        </section>

        <section id="segments">
            <h2>Segment Summary</h2>
            <table>
                <thead>
                    <tr>
                        <th>Segment</th>
                        <th style="text-align:right">Revenue Growth (YoY)</th>
                        <th style="text-align:right">Inventory Growth (YoY)</th>
                        <th style="text-align:center">Cycle Position</th>
                    </tr>
                </thead>
                <tbody>
                    {segment_rows}
                </tbody>
            </table>
        </section>

        <section id="companies">
            <h2>Company Performance</h2>

            <div class="main-chart">
                {"<img src='" + perf_chart + "' alt='Performance Bar Chart'>" if perf_chart else ""}
            </div>

            <h3 style="margin-top:30px">All Companies</h3>
            <table>
                <thead>
                    <tr>
                        <th>Ticker</th>
                        <th>Company</th>
                        <th style="text-align:right">Revenue Growth (YoY)</th>
                        <th style="text-align:right">Inventory Growth (YoY)</th>
                    </tr>
                </thead>
                <tbody>
                    {company_rows}
                </tbody>
            </table>

            <div class="main-chart" style="margin-top:40px">
                <h3>Valuation vs Performance</h3>
                {"<img src='" + val_perf_chart + "' alt='Valuation vs Performance'>" if val_perf_chart else ""}
            </div>
        </section>

        <section id="progression">
            <h2>Segment Cycle Progression</h2>
            <p style="color:#ccc;margin-bottom:20px">
                These charts show how each segment has moved through the cycle over the past several quarters.
                The star marker indicates the current position.
            </p>
            <div class="chart-grid">
                {segment_charts}
            </div>
        </section>

        <section id="methodology">
            <h2>Methodology</h2>
            <div class="methodology">
                <h3>Data Sources</h3>
                <p>All financial data is sourced from SEC EDGAR XBRL filings (10-K and 10-Q reports).</p>

                <h3 style="margin-top:20px">Metrics Calculation</h3>
                <p><strong>Revenue Growth:</strong> Year-over-year percentage change in quarterly revenue.</p>
                <p><strong>Inventory Growth:</strong> Year-over-year percentage change in ending inventory.</p>
                <p><strong>Segment Aggregation:</strong> Company metrics are aggregated within each segment using simple summation.</p>

                <h3 style="margin-top:20px">Cycle Position</h3>
                <p>The quadrant position is determined by the signs of revenue and inventory growth rates:</p>
                <ul style="color:#ccc;margin-left:20px;margin-top:10px">
                    <li>EXPANSION: Revenue > 0% and Inventory > 0%</li>
                    <li>RECOVERY: Revenue > 0% and Inventory ≤ 0%</li>
                    <li>WARNING: Revenue ≤ 0% and Inventory > 0%</li>
                    <li>CORRECTION: Revenue ≤ 0% and Inventory ≤ 0%</li>
                </ul>

                <h3 style="margin-top:20px">Limitations</h3>
                <p>- SEC data has a ~6 week lag from actual quarter end</p>
                <p>- Foreign companies (ASML, TSM) may have different reporting standards</p>
                <p>- Fiscal year ends vary by company; data is mapped to calendar quarters</p>
            </div>
        </section>

        <footer>
            <p>Semiconductor Cycle Chartbook | Data source: SEC EDGAR</p>
            <p style="margin-top:10px">Inspired by Doug O'Laughlin's Fabricated Knowledge analysis</p>
        </footer>
    </div>
</body>
</html>
"""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / "chartbook.html"
    with open(output_path, "w") as f:
        f.write(html_content)

    print(f"Generated HTML chartbook: {output_path}")
    return output_path


if __name__ == "__main__":
    generate_html()
