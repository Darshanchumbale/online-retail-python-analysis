"""Run the full Online Retail cleaning, analysis, and visualization workflow."""

from __future__ import annotations

import json
from pathlib import Path

from src.analysis import analyze_retail_data
from src.data_pipeline import build_quality_report, ensure_dataset, load_raw_data, prepare_transactions
from src.visualizations import create_visualizations


ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
OUTPUTS_DIR = ROOT / "outputs"
TABLES_DIR = OUTPUTS_DIR / "tables"
FIGURES_DIR = OUTPUTS_DIR / "figures"


def write_summary(metrics: dict, path: Path) -> None:
    summary = f"""# Analysis Summary

## Executive Metrics

- Merchandise revenue: **£{metrics['revenue_gbp']:,.0f}**
- Valid orders: **{metrics['orders']:,}**
- Known customers: **{metrics['known_customers']:,}**
- Countries: **{metrics['countries']:,}**
- Average order value: **£{metrics['average_order_value_gbp']:,.2f}**
- Invoice cancellation rate: **{metrics['cancellation_rate']:.1%}**

## Analytical Highlights

- United Kingdom revenue share: **{metrics['uk_revenue_share']:.1%}**
- Top 1% of known customers' revenue share: **{metrics['top_1_percent_customer_revenue_share']:.1%}**
- Correlation between log purchase frequency and log customer revenue: **{metrics['log_orders_revenue_correlation']:.2f}**
- IQR-flagged line outliers: **{metrics['iqr_outlier_line_share']:.1%}** of valid lines, contributing **{metrics['iqr_outlier_revenue_share']:.1%}** of revenue

Outliers are flagged and analyzed rather than automatically deleted because high-quantity wholesale purchases can be legitimate business activity.
"""
    path.write_text(summary, encoding="utf-8")


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    source_path = ensure_dataset(RAW_DIR)
    raw = load_raw_data(source_path)
    transactions, sales = prepare_transactions(raw)
    quality_report = build_quality_report(raw, transactions, sales)
    results = analyze_retail_data(transactions, sales)

    quality_report.to_csv(TABLES_DIR / "data_quality_report.csv", index=False)
    for name in [
        "monthly_performance",
        "country_performance",
        "product_performance",
        "customer_metrics",
        "customer_segments",
        "customer_concentration",
        "outlier_summary",
    ]:
        results[name].to_csv(TABLES_DIR / f"{name}.csv", index=False)
    results["customer_relationships"].to_csv(TABLES_DIR / "customer_relationships.csv")

    sample_columns = [
        "InvoiceNo",
        "InvoiceDate",
        "StockCode",
        "Description",
        "Quantity",
        "UnitPrice",
        "CustomerID",
        "Country",
        "Revenue",
        "InvoiceMonth",
        "DayOfWeek",
        "Hour",
    ]
    sales[sample_columns].sample(n=5000, random_state=42).sort_values("InvoiceDate").to_csv(
        PROCESSED_DIR / "cleaned_transactions_sample.csv", index=False
    )

    metrics = results["metrics"]
    (OUTPUTS_DIR / "key_metrics.json").write_text(
        json.dumps(metrics, indent=2), encoding="utf-8"
    )
    write_summary(metrics, OUTPUTS_DIR / "analysis_summary.md")
    create_visualizations(results, FIGURES_DIR)

    print("Analysis complete")
    print(f"Raw rows: {len(raw):,}")
    print(f"Valid sales lines: {len(sales):,}")
    print(f"Revenue: £{metrics['revenue_gbp']:,.2f}")
    print(f"Orders: {metrics['orders']:,}")
    print(f"Known customers: {metrics['known_customers']:,}")
    print(f"Cancellation rate: {metrics['cancellation_rate']:.2%}")


if __name__ == "__main__":
    main()

