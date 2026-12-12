"""Business metrics, trends, relationships, segments, and outlier analysis."""

from __future__ import annotations

import numpy as np
import pandas as pd


def analyze_retail_data(
    transactions: pd.DataFrame, sales: pd.DataFrame
) -> dict[str, pd.DataFrame | dict[str, float | int | str]]:
    """Build all reusable analysis tables from the cleaned transaction data."""
    invoice_sales = sales.groupby("InvoiceNo", as_index=False).agg(
        InvoiceDate=("InvoiceDate", "min"),
        Revenue=("Revenue", "sum"),
        Units=("Quantity", "sum"),
        Country=("Country", "first"),
        CustomerID=("CustomerID", "first"),
    )

    cancelled_invoices = transactions.loc[transactions["IsCancelledInvoice"], "InvoiceNo"].nunique()
    total_invoices = transactions["InvoiceNo"].nunique()
    cancellation_value = (
        transactions.loc[
            transactions["IsCancelledInvoice"] & transactions["UnitPrice"].gt(0), "LineValue"
        ]
        .abs()
        .sum()
    )

    customer_sales = sales.dropna(subset=["CustomerID"]).copy()
    customer_metrics = customer_sales.groupby("CustomerID", as_index=False).agg(
        Orders=("InvoiceNo", "nunique"),
        Revenue=("Revenue", "sum"),
        Units=("Quantity", "sum"),
        FirstPurchase=("InvoiceDate", "min"),
        LastPurchase=("InvoiceDate", "max"),
        Countries=("Country", "nunique"),
    )
    snapshot_date = sales["InvoiceDate"].max().normalize() + pd.Timedelta(days=1)
    customer_metrics["RecencyDays"] = (
        snapshot_date - customer_metrics["LastPurchase"].dt.normalize()
    ).dt.days
    customer_metrics["AverageOrderValue"] = customer_metrics["Revenue"] / customer_metrics["Orders"]

    revenue_q75 = customer_metrics["Revenue"].quantile(0.75)
    revenue_median = customer_metrics["Revenue"].median()
    order_q75 = customer_metrics["Orders"].quantile(0.75)
    recency_q25 = customer_metrics["RecencyDays"].quantile(0.25)
    recency_q75 = customer_metrics["RecencyDays"].quantile(0.75)

    conditions = [
        (customer_metrics["Revenue"] >= revenue_q75)
        & (customer_metrics["Orders"] >= order_q75)
        & (customer_metrics["RecencyDays"] <= recency_q25),
        (customer_metrics["RecencyDays"] >= recency_q75)
        & (customer_metrics["Revenue"] >= revenue_median),
        (customer_metrics["Orders"] >= order_q75),
        (customer_metrics["Revenue"] >= revenue_q75),
        (customer_metrics["Orders"] <= 2)
        & (customer_metrics["RecencyDays"] <= recency_q25),
    ]
    labels = ["Champions", "At Risk", "Loyal", "High Value", "New"]
    customer_metrics["Segment"] = np.select(conditions, labels, default="Occasional")

    segment_summary = customer_metrics.groupby("Segment", as_index=False).agg(
        Customers=("CustomerID", "nunique"),
        Revenue=("Revenue", "sum"),
        AverageOrders=("Orders", "mean"),
        AverageRecencyDays=("RecencyDays", "mean"),
    )
    segment_summary["RevenueShare"] = segment_summary["Revenue"] / segment_summary["Revenue"].sum()

    monthly = sales.groupby("InvoiceMonth", as_index=False).agg(
        Revenue=("Revenue", "sum"),
        Orders=("InvoiceNo", "nunique"),
        Units=("Quantity", "sum"),
        Customers=("CustomerID", "nunique"),
    )
    monthly["AverageOrderValue"] = monthly["Revenue"] / monthly["Orders"]

    cancellation_month = transactions.copy()
    cancellation_month["InvoiceMonth"] = cancellation_month["InvoiceDate"].dt.to_period("M").astype(str)
    monthly_invoice_counts = cancellation_month.groupby("InvoiceMonth")["InvoiceNo"].nunique()
    monthly_cancel_counts = (
        cancellation_month.loc[cancellation_month["IsCancelledInvoice"]]
        .groupby("InvoiceMonth")["InvoiceNo"]
        .nunique()
    )
    monthly["CancellationRate"] = (
        monthly["InvoiceMonth"].map(monthly_cancel_counts).fillna(0)
        / monthly["InvoiceMonth"].map(monthly_invoice_counts)
    )

    countries = sales.groupby("Country", as_index=False).agg(
        Revenue=("Revenue", "sum"),
        Orders=("InvoiceNo", "nunique"),
        Customers=("CustomerID", "nunique"),
        Units=("Quantity", "sum"),
    )
    countries["RevenueShare"] = countries["Revenue"] / countries["Revenue"].sum()
    countries["AverageOrderValue"] = countries["Revenue"] / countries["Orders"]
    countries = countries.sort_values("Revenue", ascending=False).reset_index(drop=True)

    products = sales.groupby(["StockCode", "Description"], as_index=False).agg(
        Revenue=("Revenue", "sum"),
        Units=("Quantity", "sum"),
        Orders=("InvoiceNo", "nunique"),
        AverageUnitPrice=("UnitPrice", "mean"),
    )
    products = products.sort_values("Revenue", ascending=False).reset_index(drop=True)

    concentration = customer_metrics.sort_values("Revenue", ascending=False).reset_index(drop=True)
    concentration["CustomerNumber"] = np.arange(1, len(concentration) + 1)
    concentration["CustomerPercent"] = concentration["CustomerNumber"] / len(concentration)
    concentration["CumulativeRevenueShare"] = concentration["Revenue"].cumsum() / concentration["Revenue"].sum()

    q1 = sales["Revenue"].quantile(0.25)
    q3 = sales["Revenue"].quantile(0.75)
    iqr = q3 - q1
    iqr_upper = q3 + 1.5 * iqr
    p99 = sales["Revenue"].quantile(0.99)
    sales["IsRevenueOutlier"] = sales["Revenue"] > iqr_upper
    outlier_rows = int(sales["IsRevenueOutlier"].sum())
    outlier_revenue = sales.loc[sales["IsRevenueOutlier"], "Revenue"].sum()
    outlier_summary = pd.DataFrame(
        {
            "Metric": [
                "Revenue Q1",
                "Revenue Q3",
                "IQR upper bound",
                "99th percentile",
                "Maximum line revenue",
                "IQR outlier lines",
                "IQR outlier line share",
                "IQR outlier revenue share",
            ],
            "Value": [
                q1,
                q3,
                iqr_upper,
                p99,
                sales["Revenue"].max(),
                outlier_rows,
                outlier_rows / len(sales),
                outlier_revenue / sales["Revenue"].sum(),
            ],
        }
    )

    customer_relationships = customer_metrics[
        ["Orders", "Revenue", "Units", "RecencyDays", "AverageOrderValue"]
    ].corr(method="pearson")
    if len(customer_metrics) >= 2:
        log_order_revenue_correlation = float(
            np.corrcoef(
                np.log1p(customer_metrics["Orders"]),
                np.log1p(customer_metrics["Revenue"]),
            )[0, 1]
        )
    else:
        log_order_revenue_correlation = float("nan")

    top_one_percent_count = max(1, int(np.ceil(len(concentration) * 0.01)))
    top_one_percent_share = concentration.head(top_one_percent_count)["Revenue"].sum() / concentration["Revenue"].sum()
    known_customer_revenue = customer_sales["Revenue"].sum()
    uk_revenue_share = countries.loc[countries["Country"] == "United Kingdom", "RevenueShare"].iloc[0]

    metrics: dict[str, float | int | str] = {
        "raw_deduplicated_lines": int(len(transactions)),
        "valid_sales_lines": int(len(sales)),
        "sales_date_start": str(sales["InvoiceDate"].min()),
        "sales_date_end": str(sales["InvoiceDate"].max()),
        "revenue_gbp": float(sales["Revenue"].sum()),
        "orders": int(invoice_sales["InvoiceNo"].nunique()),
        "units": int(sales["Quantity"].sum()),
        "known_customers": int(customer_metrics["CustomerID"].nunique()),
        "countries": int(sales["Country"].nunique()),
        "average_order_value_gbp": float(invoice_sales["Revenue"].mean()),
        "median_order_value_gbp": float(invoice_sales["Revenue"].median()),
        "cancelled_invoices": int(cancelled_invoices),
        "cancellation_rate": float(cancelled_invoices / total_invoices),
        "estimated_cancellation_value_gbp": float(cancellation_value),
        "unknown_customer_revenue_share": float(1 - known_customer_revenue / sales["Revenue"].sum()),
        "uk_revenue_share": float(uk_revenue_share),
        "top_1_percent_customer_revenue_share": float(top_one_percent_share),
        "log_orders_revenue_correlation": log_order_revenue_correlation,
        "iqr_outlier_line_share": float(outlier_rows / len(sales)),
        "iqr_outlier_revenue_share": float(outlier_revenue / sales["Revenue"].sum()),
    }

    return {
        "metrics": metrics,
        "monthly_performance": monthly,
        "country_performance": countries,
        "product_performance": products,
        "customer_metrics": customer_metrics.sort_values("Revenue", ascending=False),
        "customer_segments": segment_summary.sort_values("Revenue", ascending=False),
        "customer_concentration": concentration,
        "customer_relationships": customer_relationships,
        "outlier_summary": outlier_summary,
        "sales_with_outliers": sales,
    }
