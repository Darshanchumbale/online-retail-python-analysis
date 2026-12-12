"""Publication-ready visualizations for the Online Retail analysis."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, PercentFormatter
import numpy as np
import pandas as pd
import seaborn as sns


NAVY = "#19324D"
TEAL = "#2A9D8F"
BLUE = "#457B9D"
GOLD = "#E9C46A"
CORAL = "#E76F51"
MUTED = "#64748B"
PALETTE = [TEAL, BLUE, GOLD, CORAL, "#6A4C93", "#2E7D32"]


def _money_millions(value: float, _position: float) -> str:
    return f"£{value / 1_000_000:.1f}M"


def _money_thousands(value: float, _position: float) -> str:
    return f"£{value / 1_000:.0f}K"


def _save(fig: plt.Figure, path: Path) -> None:
    fig.savefig(path, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def configure_style() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.titleweight": "bold",
            "axes.titlesize": 13,
            "axes.labelcolor": NAVY,
            "axes.titlecolor": NAVY,
            "text.color": NAVY,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "grid.color": "#DCE3EA",
            "grid.alpha": 0.75,
        }
    )


def create_visualizations(results: dict, figures_dir: Path) -> None:
    figures_dir.mkdir(parents=True, exist_ok=True)
    configure_style()

    monthly = results["monthly_performance"].copy()
    monthly["MonthDate"] = pd.to_datetime(monthly["InvoiceMonth"])
    countries = results["country_performance"]
    products = results["product_performance"]
    segments = results["customer_segments"]
    concentration = results["customer_concentration"]
    customers = results["customer_metrics"]
    sales = results["sales_with_outliers"]

    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(monthly["MonthDate"], monthly["Revenue"], color=TEAL, linewidth=2.8, marker="o")
    ax.fill_between(monthly["MonthDate"], monthly["Revenue"], color=TEAL, alpha=0.12)
    ax.set_title("Monthly Merchandise Revenue")
    ax.set_xlabel("")
    ax.set_ylabel("Revenue")
    ax.yaxis.set_major_formatter(FuncFormatter(_money_millions))
    ax.tick_params(axis="x", rotation=45)
    sns.despine(ax=ax)
    _save(fig, figures_dir / "monthly_revenue.png")

    international = countries.loc[countries["Country"] != "United Kingdom"].nlargest(10, "Revenue")
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(data=international, y="Country", x="Revenue", color=BLUE, ax=ax)
    ax.set_title("Top International Markets by Revenue")
    ax.set_xlabel("Revenue")
    ax.set_ylabel("")
    ax.xaxis.set_major_formatter(FuncFormatter(_money_thousands))
    sns.despine(ax=ax)
    _save(fig, figures_dir / "top_international_markets.png")

    top_products = products.nlargest(10, "Revenue").sort_values("Revenue")
    fig, ax = plt.subplots(figsize=(11, 6.5))
    sns.barplot(data=top_products, y="Description", x="Revenue", color=GOLD, ax=ax)
    ax.set_title("Top Merchandise Products by Revenue")
    ax.set_xlabel("Revenue")
    ax.set_ylabel("")
    ax.xaxis.set_major_formatter(FuncFormatter(_money_thousands))
    sns.despine(ax=ax)
    _save(fig, figures_dir / "top_products.png")

    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(
        monthly["MonthDate"],
        monthly["CancellationRate"],
        color=CORAL,
        linewidth=2.6,
        marker="o",
    )
    ax.set_title("Monthly Invoice Cancellation Rate")
    ax.set_xlabel("")
    ax.set_ylabel("Cancellation rate")
    ax.yaxis.set_major_formatter(PercentFormatter(1.0))
    ax.tick_params(axis="x", rotation=45)
    sns.despine(ax=ax)
    _save(fig, figures_dir / "monthly_cancellation_rate.png")

    fig, ax = plt.subplots(figsize=(8.5, 6))
    ax.plot(
        concentration["CustomerPercent"],
        concentration["CumulativeRevenueShare"],
        color=TEAL,
        linewidth=3,
    )
    ax.plot([0, 1], [0, 1], linestyle="--", color="#A0AEC0", label="Equal distribution")
    ax.axhline(0.8, color=CORAL, linestyle=":", linewidth=1.5)
    ax.set_title("Customer Revenue Concentration")
    ax.set_xlabel("Cumulative share of customers")
    ax.set_ylabel("Cumulative share of known-customer revenue")
    ax.xaxis.set_major_formatter(PercentFormatter(1.0))
    ax.yaxis.set_major_formatter(PercentFormatter(1.0))
    ax.legend(frameon=False)
    sns.despine(ax=ax)
    _save(fig, figures_dir / "customer_revenue_concentration.png")

    fig, ax = plt.subplots(figsize=(9, 6.5))
    sns.scatterplot(
        data=customers,
        x="Orders",
        y="Revenue",
        hue="Segment",
        palette=dict(zip(sorted(customers["Segment"].unique()), PALETTE)),
        alpha=0.7,
        s=42,
        linewidth=0,
        ax=ax,
    )
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title("Purchase Frequency and Customer Revenue")
    ax.set_xlabel("Orders (log scale)")
    ax.set_ylabel("Revenue (log scale)")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"£{value:,.0f}"))
    ax.legend(title="Segment", frameon=False, bbox_to_anchor=(1.02, 1), loc="upper left")
    sns.despine(ax=ax)
    _save(fig, figures_dir / "frequency_vs_revenue.png")

    fig, ax = plt.subplots(figsize=(10, 5.5))
    log_revenue = np.log10(sales["Revenue"].clip(lower=0.01))
    sns.histplot(log_revenue, bins=70, color=BLUE, ax=ax)
    p99 = sales["Revenue"].quantile(0.99)
    ax.axvline(np.log10(p99), color=CORAL, linestyle="--", linewidth=2, label=f"99th percentile: £{p99:,.0f}")
    ax.set_title("Line Revenue Distribution and High-Value Outliers")
    ax.set_xlabel("Line revenue (log10 scale)")
    ax.set_ylabel("Transaction lines")
    ax.legend(frameon=False)
    sns.despine(ax=ax)
    _save(fig, figures_dir / "revenue_outliers.png")

    fig, ax = plt.subplots(figsize=(10, 5.8))
    segment_plot = segments.sort_values("Revenue")
    sns.barplot(data=segment_plot, y="Segment", x="Revenue", hue="Segment", palette=PALETTE, legend=False, ax=ax)
    ax.set_title("Known-Customer Revenue by Behavioral Segment")
    ax.set_xlabel("Revenue")
    ax.set_ylabel("")
    ax.xaxis.set_major_formatter(FuncFormatter(_money_millions))
    sns.despine(ax=ax)
    _save(fig, figures_dir / "customer_segments.png")

    create_executive_summary(results, figures_dir / "executive_summary.png")


def create_executive_summary(results: dict, output_path: Path) -> None:
    monthly = results["monthly_performance"].copy()
    monthly["MonthDate"] = pd.to_datetime(monthly["InvoiceMonth"])
    countries = results["country_performance"]
    segments = results["customer_segments"].sort_values("Revenue")
    concentration = results["customer_concentration"]
    metrics = results["metrics"]

    fig = plt.figure(figsize=(16, 10), facecolor="white")
    grid = fig.add_gridspec(3, 2, height_ratios=[0.34, 1, 1], hspace=0.45, wspace=0.28)
    title_ax = fig.add_subplot(grid[0, :])
    title_ax.axis("off")
    title_ax.text(0, 0.88, "UCI Online Retail: Business Performance Analysis", fontsize=23, fontweight="bold", color=NAVY)
    title_ax.text(0, 0.48, "Cleaned and analyzed with Python + Pandas | Dec 2010–Dec 2011", fontsize=12, color=MUTED)
    kpis = [
        ("MERCHANDISE REVENUE", f"£{metrics['revenue_gbp']/1_000_000:.2f}M"),
        ("VALID ORDERS", f"{metrics['orders']:,}"),
        ("KNOWN CUSTOMERS", f"{metrics['known_customers']:,}"),
        ("CANCELLATION RATE", f"{metrics['cancellation_rate']:.1%}"),
    ]
    for index, (label, value) in enumerate(kpis):
        x = index * 0.25
        title_ax.text(x, 0.12, label, fontsize=9, fontweight="bold", color=MUTED)
        title_ax.text(x, -0.23, value, fontsize=18, fontweight="bold", color=[TEAL, BLUE, GOLD, CORAL][index])

    ax1 = fig.add_subplot(grid[1, 0])
    ax1.plot(monthly["MonthDate"], monthly["Revenue"], color=TEAL, linewidth=2.5, marker="o", markersize=4)
    ax1.fill_between(monthly["MonthDate"], monthly["Revenue"], color=TEAL, alpha=0.10)
    ax1.set_title("Monthly Revenue Trend")
    ax1.set_xlabel("")
    ax1.set_ylabel("")
    ax1.yaxis.set_major_formatter(FuncFormatter(_money_millions))
    ax1.tick_params(axis="x", rotation=35)

    ax2 = fig.add_subplot(grid[1, 1])
    international = countries.loc[countries["Country"] != "United Kingdom"].nlargest(7, "Revenue").sort_values("Revenue")
    sns.barplot(data=international, y="Country", x="Revenue", color=BLUE, ax=ax2)
    ax2.set_title("Top International Markets")
    ax2.set_xlabel("")
    ax2.set_ylabel("")
    ax2.xaxis.set_major_formatter(FuncFormatter(_money_thousands))

    ax3 = fig.add_subplot(grid[2, 0])
    sns.barplot(data=segments, y="Segment", x="Revenue", hue="Segment", palette=PALETTE, legend=False, ax=ax3)
    ax3.set_title("Revenue by Customer Segment")
    ax3.set_xlabel("")
    ax3.set_ylabel("")
    ax3.xaxis.set_major_formatter(FuncFormatter(_money_millions))

    ax4 = fig.add_subplot(grid[2, 1])
    ax4.plot(concentration["CustomerPercent"], concentration["CumulativeRevenueShare"], color=TEAL, linewidth=2.8)
    ax4.plot([0, 1], [0, 1], linestyle="--", color="#A0AEC0")
    ax4.set_title("Customer Revenue Concentration")
    ax4.set_xlabel("Share of customers")
    ax4.set_ylabel("Share of revenue")
    ax4.xaxis.set_major_formatter(PercentFormatter(1.0))
    ax4.yaxis.set_major_formatter(PercentFormatter(1.0))

    for ax in [ax1, ax2, ax3, ax4]:
        sns.despine(ax=ax)
    fig.text(0.01, 0.012, "Source: UCI Machine Learning Repository, Online Retail (CC BY 4.0). Positive merchandise sales; cancellations analyzed separately.", fontsize=9, color=MUTED)
    _save(fig, output_path)

