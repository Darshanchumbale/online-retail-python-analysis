# Online Retail Python Data Analysis

A reproducible Python and Pandas portfolio project analyzing **541,909 real-world transaction lines** from a UK-based online retailer. The workflow cleans data-quality issues, transforms line-level transactions into business metrics, evaluates customer behavior, flags outliers, and communicates findings through publication-ready visualizations.

![Executive summary of the Online Retail analysis](outputs/figures/executive_summary.png)

## Business Questions

- How do revenue and order volume change over time?
- Which markets and products contribute the most merchandise revenue?
- How concentrated is revenue across customers?
- What is the relationship between purchase frequency and customer value?
- How large is the cancellation opportunity?
- Are extreme transaction values errors, or potentially meaningful wholesale activity?

## Key Findings

- Positive merchandise sales produced **£10.25M in revenue** across **19,773 orders** and **5.56M units**.
- The **United Kingdom generated 85.1% of revenue**; the Netherlands and EIRE were the two largest international markets.
- **November 2011 was the strongest complete month**, generating **£1.45M** from 2,751 orders. December 2011 is partial and is not treated as a comparable full month.
- The **invoice cancellation rate was 14.8%**, representing approximately **£894K in cancelled line value**.
- Purchase frequency and customer revenue had a strong positive relationship: **0.81 correlation on log-transformed values**.
- The top **1% of known customers generated 32.2%** of known-customer revenue.
- The **Champions** segment contained 496 customers but generated **50.4% of known-customer revenue**.
- IQR-flagged high-value lines represented **7.9% of valid sales lines and 50.5% of revenue**. They were retained because the retailer serves wholesalers and extreme quantities can reflect legitimate bulk orders.

## Data Cleaning and Transformation

The source includes duplicates, missing identifiers, cancellations, nonpositive values, administrative stock codes, and extreme quantities. The pipeline applies documented rules:

| Issue | Treatment |
|---|---|
| 5,268 exact duplicate lines | Remove once before analysis |
| 135,080 missing customer IDs | Retain for overall trends; exclude from customer analysis |
| 9,251 cancellation lines | Analyze separately; exclude from positive sales |
| Nonpositive quantity or price | Exclude from positive merchandise sales |
| Missing descriptions | Exclude from merchandise analysis |
| Administrative stock codes | Exclude from product and revenue analysis |
| Extreme line values | Flag and analyze; do not automatically delete |

The final analysis population contains **522,504 valid merchandise sales lines**.

## Python Techniques Demonstrated

- Pandas data loading, type management, validation, and missing-value handling
- Duplicate removal and transparent record-level quality flags
- Vectorized feature engineering for revenue, dates, cancellations, and merchandise scope
- `groupby`, aggregation, sorting, ranking, quantiles, joins, and correlation analysis
- Customer-level behavioral segmentation and revenue-concentration analysis
- IQR and percentile-based outlier analysis
- Matplotlib and Seaborn visualization with reusable formatting functions
- Modular code, automated source download, reproducible outputs, and unit tests

## Repository Structure

```text
online-retail-python-analysis/
├── data/
│   ├── processed/cleaned_transactions_sample.csv
│   └── raw/.gitkeep
├── notebooks/online_retail_analysis.ipynb
├── outputs/
│   ├── figures/
│   ├── tables/
│   ├── analysis_summary.md
│   └── key_metrics.json
├── src/
│   ├── analysis.py
│   ├── data_pipeline.py
│   └── visualizations.py
├── tests/test_pipeline.py
├── DATA_SOURCE.md
├── requirements.txt
└── run_analysis.py
```

## Run the Project

```bash
python -m venv .venv
```

Activate the environment, then run:

```bash
pip install -r requirements.txt
python run_analysis.py
python -m unittest discover -s tests -v
```

The first analysis run downloads the official UCI workbook. It then recreates all tables, metrics, charts, and the deterministic cleaned sample.

## Selected Visualizations

### Revenue Trend

![Monthly merchandise revenue](outputs/figures/monthly_revenue.png)

### Customer Value Relationship

![Purchase frequency and customer revenue](outputs/figures/frequency_vs_revenue.png)

### Outlier Analysis

![Line revenue outliers](outputs/figures/revenue_outliers.png)

## Data Source and Limitations

The project uses the [UCI Online Retail dataset](https://archive.ics.uci.edu/dataset/352/online+retail), created by Daqing Chen and licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The data covers December 1, 2010 through December 9, 2011. See [DATA_SOURCE.md](DATA_SOURCE.md) for the citation, field definitions, scope decisions, and limitations.

Merchandise revenue is calculated from positive, noncancelled product lines and should not be interpreted as audited net revenue or profit. Customer analysis excludes records without a customer ID. December 2011 is a partial month.
