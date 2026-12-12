# Data Source and License

## UCI Online Retail

- **Publisher:** UCI Machine Learning Repository
- **Dataset:** [Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail)
- **DOI:** [10.24432/C5BW33](https://doi.org/10.24432/C5BW33)
- **Creator:** Daqing Chen
- **License:** [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/)
- **Coverage:** Transactions from December 1, 2010 through December 9, 2011
- **Source size:** 541,909 transaction lines

## Citation

Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33

## Reproducibility

The raw workbook is intentionally excluded from version control. Running `python run_analysis.py` downloads the official ZIP file directly from UCI when the workbook is not already available in `data/raw/`.

The repository includes a deterministic 5,000-row cleaned sample for convenient inspection. All published metrics and charts are generated from the complete source dataset.

## Analytical Scope

- Exact duplicate rows are removed once.
- An invoice number beginning with `C` is treated as a cancelled invoice, matching UCI's definition.
- Positive merchandise sales require positive quantity, positive unit price, a description, a valid date, and a stock code beginning with a digit.
- Administrative stock codes such as postage and fees are excluded from merchandise performance.
- Missing customer IDs are retained for overall sales trends but excluded from customer-level analysis.
- Outliers are flagged and analyzed, not automatically removed, because unusually large wholesale transactions may be legitimate.

