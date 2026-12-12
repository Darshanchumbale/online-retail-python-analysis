# Resume and Interview Materials

## Recommended Resume Entry

**Online Retail Data Analysis** | Python, Pandas, Matplotlib, Seaborn

- Cleaned and transformed 541K+ real-world transaction records with Python and Pandas, addressing 5,268 duplicates, missing customer IDs, cancellations, nonpositive values, and administrative records.
- Analyzed revenue, products, markets, customer behavior, and outliers; built eight visualizations revealing £10.25M in merchandise revenue, 85.1% UK concentration, a 14.8% invoice cancellation rate, and strong customer-value concentration.

## Concise Resume Bullet

Cleaned and analyzed 541K+ real-world retail transaction records using Python and Pandas; handled duplicates, missing identifiers, cancellations, and outliers, then built customer segments and eight visualizations that revealed £10.25M in merchandise revenue, 85.1% UK concentration, and a 14.8% invoice cancellation rate.

## 30-Second Interview Summary

I used the UCI Online Retail dataset because it contains real transaction-level issues rather than perfectly clean classroom data. I built a reproducible Python pipeline that downloads the source, preserves identifiers as strings, removes exact duplicates, separates cancelled invoices, handles missing customer IDs differently for sales and customer analysis, and excludes administrative records from merchandise metrics. I then analyzed monthly performance, markets, products, customer concentration, behavioral segments, correlations, and outliers. The strongest insight was that 496 Champion customers generated just over half of known-customer revenue, while the overall cancellation rate was 14.8%, creating a clear retention and process-improvement opportunity.

## Interview Discussion Points

- Why missing customer IDs were retained for overall revenue but excluded from customer segmentation
- Why cancellation status follows UCI's `InvoiceNo` convention rather than relying only on negative quantity
- Why outliers were flagged instead of automatically removed in a wholesaler-heavy business
- Why positive merchandise revenue is not described as audited net revenue or profit
- How the 0.81 log-transformed frequency/revenue correlation supports customer-retention strategy
- Why December 2011 is disclosed as a partial month
- How modular code, tests, automated downloads, and saved outputs make the analysis reproducible

