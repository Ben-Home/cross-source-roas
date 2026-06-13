# cross-source-roas

**Reconcile Meta Ads spend with Shopify revenue in 3 lines of Python.**  
Cross-source attribution without the CSV ritual.

[![PyPI version](https://badge.fury.io/py/cross-source-roas.svg)](https://pypi.org/project/cross-source-roas/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)

---

## The Problem

You run Facebook/Instagram ads. You sell on Shopify.

**Meta Ads Manager says one thing. Shopify says another.**  
Neither platform agrees on revenue. You end up exporting CSVs from both, pasting them into a spreadsheet, writing VLOOKUPs, and hoping the numbers make sense.

They never do.

## The Solution

```python
from cross_source_roas import reconcile

table = reconcile("shopify_orders.csv", "meta_ads.csv")
print(table.summary())
```

**That's it.** Three lines. No spreadsheet. No VLOOKUP. No guessing.

### What you get

```
==========================================================
  Cross-Source ROAS Reconciliation Summary
==========================================================
  Total Shopify Revenue:  $   12,450.00
  Total Meta Ads Spend:   $    4,200.00
  Blended ROAS:                    2.96x
  Margin (Rev - Spend):   $    8,250.00
  Days Reconciled:                  30
==========================================================
```

A day-by-day reconciliation table with:

| Column | Description |
|---|---|
| `shopify_revenue` | Daily sum of Shopify order totals |
| `meta_spend` | Daily sum of Meta ad spend |
| `roas` | Return on ad spend (revenue / spend) |
| `margin` | Revenue minus spend |

## Installation

```bash
pip install cross-source-roas
```

Requirements: Python 3.9+ and pandas.

## Usage

### Basic (3 lines)

```python
from cross_source_roas import reconcile

table = reconcile("shopify_orders.csv", "meta_ads.csv")
print(table.summary())
```

### Custom column names

If your CSVs use different column names:

```python
table = reconcile(
    "shopify_export.csv",
    "facebook_insights.csv",
    shopify_date_col="Created At",
    shopify_revenue_col="Total",
    meta_date_col="Date",
    meta_spend_col="Spend",
)
```

### Export to CSV

```python
table.to_csv("reconciliation.csv")
```

### Access as DataFrame

```python
df = table.to_dataframe()
# Use with pandas, matplotlib, or any data tool
```

## CSV Format Expectations

### Shopify Orders Export

Export from **Shopify Admin → Orders → Export**. The default columns work out of the box:

| Created At | Total |
|---|---|
| 2026-01-15 | 49.99 |
| 2026-01-15 | 29.00 |

### Meta Ads Insights Export

Export from **Meta Ads Manager → Ads Reporting → Export Table**. The default columns work:

| Date | Spend |
|---|---|
| 2026-01-15 | 35.50 |
| 2026-01-16 | 42.00 |

## Why This Exists

Marketing teams spend hours every week reconciling ad platforms against their store revenue. This package does it automatically so you can:

- **Stop guessing** which campaigns actually drive revenue
- **Catch discrepancies** before they become budget problems  
- **Build trust** across marketing and finance teams

## Go Deeper: CorpusIQ

For **multi-channel reconciliation across 37+ sources** — Google Ads, TikTok, Klaviyo, GA4, Stripe, QuickBooks, and more — use **[CorpusIQ](https://corpusiq.io)**.

CorpusIQ connects all your revenue and marketing data sources into one unified view. Built for teams that need more than two CSVs.

[→ Try CorpusIQ](https://corpusiq.io)

## License

MIT © 2026 Ben Home
