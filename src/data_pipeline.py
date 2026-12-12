"""Loading, cleaning, validation, and data-quality reporting."""

from __future__ import annotations

from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile

import pandas as pd


DATASET_URL = "https://archive.ics.uci.edu/static/public/352/online%2Bretail.zip"
DATASET_FILE = "Online Retail.xlsx"
EXPECTED_COLUMNS = {
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country",
}


def ensure_dataset(raw_dir: Path) -> Path:
    """Download and extract the UCI source file when it is not present."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    workbook_path = raw_dir / DATASET_FILE
    if workbook_path.exists():
        return workbook_path

    zip_path = raw_dir / "online_retail.zip"
    print(f"Downloading UCI Online Retail data to {zip_path} ...")
    urlretrieve(DATASET_URL, zip_path)
    with ZipFile(zip_path) as archive:
        archive.extract(DATASET_FILE, raw_dir)
    return workbook_path


def load_raw_data(path: Path) -> pd.DataFrame:
    """Load the source workbook with identifier columns preserved as strings."""
    data = pd.read_excel(
        path,
        dtype={"InvoiceNo": "string", "StockCode": "string", "CustomerID": "string"},
    )
    missing_columns = EXPECTED_COLUMNS.difference(data.columns)
    if missing_columns:
        raise ValueError(f"Source file is missing expected columns: {sorted(missing_columns)}")
    return data


def prepare_transactions(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Standardize fields, create audit flags, and return valid merchandise sales."""
    transactions = raw.copy()
    for column in ["InvoiceNo", "StockCode", "Country"]:
        transactions[column] = transactions[column].astype("string").str.strip()

    transactions["Description"] = (
        transactions["Description"]
        .astype("string")
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )
    transactions["InvoiceDate"] = pd.to_datetime(transactions["InvoiceDate"], errors="coerce")
    transactions["Quantity"] = pd.to_numeric(transactions["Quantity"], errors="coerce")
    transactions["UnitPrice"] = pd.to_numeric(transactions["UnitPrice"], errors="coerce")

    transactions = transactions.drop_duplicates().reset_index(drop=True)
    transactions["IsCancelledInvoice"] = transactions["InvoiceNo"].str.upper().str.startswith("C", na=False)
    transactions["IsCancellation"] = transactions["IsCancelledInvoice"] | transactions["Quantity"].lt(0)
    transactions["HasCustomerID"] = transactions["CustomerID"].notna()
    transactions["IsMerchandise"] = transactions["StockCode"].str.match(r"^\d", na=False)
    transactions["LineValue"] = transactions["Quantity"] * transactions["UnitPrice"]

    valid_mask = (
        ~transactions["IsCancellation"]
        & transactions["Quantity"].gt(0)
        & transactions["UnitPrice"].gt(0)
        & transactions["Description"].notna()
        & transactions["InvoiceDate"].notna()
        & transactions["IsMerchandise"]
    )
    sales = transactions.loc[valid_mask].copy()
    sales["Revenue"] = sales["LineValue"]
    sales["InvoiceMonth"] = sales["InvoiceDate"].dt.to_period("M").astype(str)
    sales["OrderDate"] = sales["InvoiceDate"].dt.date
    sales["Year"] = sales["InvoiceDate"].dt.year
    sales["Month"] = sales["InvoiceDate"].dt.month
    sales["MonthName"] = sales["InvoiceDate"].dt.strftime("%b")
    sales["DayOfWeek"] = sales["InvoiceDate"].dt.day_name()
    sales["Hour"] = sales["InvoiceDate"].dt.hour

    validate_sales(sales)
    return transactions, sales


def validate_sales(sales: pd.DataFrame) -> None:
    """Fail fast if the cleaned sales dataset violates core assumptions."""
    if sales.empty:
        raise ValueError("No valid merchandise sales remain after cleaning.")
    if sales.duplicated().any():
        raise ValueError("Duplicate rows remain in the cleaned sales dataset.")
    if not sales["Quantity"].gt(0).all():
        raise ValueError("Cleaned sales contains nonpositive quantity values.")
    if not sales["UnitPrice"].gt(0).all():
        raise ValueError("Cleaned sales contains nonpositive price values.")
    if not sales["Revenue"].gt(0).all():
        raise ValueError("Cleaned sales contains nonpositive revenue values.")


def build_quality_report(
    raw: pd.DataFrame, transactions: pd.DataFrame, sales: pd.DataFrame
) -> pd.DataFrame:
    """Document source issues, treatment decisions, and their scale."""
    raw_rows = len(raw)
    records = [
        ("Raw transaction lines", raw_rows, "Source population"),
        ("Exact duplicate lines", int(raw.duplicated().sum()), "Removed once"),
        (
            "Missing customer IDs",
            int(raw["CustomerID"].isna().sum()),
            "Retained for sales trends; excluded from customer analysis",
        ),
        (
            "Missing descriptions",
            int(raw["Description"].isna().sum()),
            "Excluded from merchandise sales",
        ),
        (
            "Cancellation lines",
            int(transactions["IsCancelledInvoice"].sum()),
            "Measured separately; excluded from positive sales",
        ),
        (
            "Nonpositive quantity lines",
            int(transactions["Quantity"].le(0).sum()),
            "Excluded from positive sales",
        ),
        (
            "Nonpositive price lines",
            int(transactions["UnitPrice"].le(0).sum()),
            "Excluded from positive sales",
        ),
        (
            "Administrative/non-merchandise lines",
            int((~transactions["IsMerchandise"]).sum()),
            "Excluded from product and revenue analysis",
        ),
        ("Valid merchandise sales lines", len(sales), "Primary analysis population"),
    ]
    report = pd.DataFrame(records, columns=["Metric", "Rows", "Treatment"])
    report["PercentOfRaw"] = report["Rows"] / raw_rows
    return report[["Metric", "Rows", "PercentOfRaw", "Treatment"]]
