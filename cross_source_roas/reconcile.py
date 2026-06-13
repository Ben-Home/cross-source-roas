"""
Cross-Source ROAS Reconciliation

Reconcile Meta Ads campaign spend with Shopify order revenue
using a simple, opinionated date-keyed merge.

Expected CSV formats
--------------------
Shopify Orders Export (orders):
    Required columns: Created At, Total
    Currency is assumed to match unless otherwise specified.

Meta Ads Insights Export (ads):
    Required columns: Date (YYYY-MM-DD), Spend
    Optional: Campaign Name, Impressions, Clicks

Returns
-------
ReconciliationTable
    A DataFrame subclass with:
      - date (index)
      - shopify_revenue — daily sum of order totals
      - meta_spend — daily sum of ad spend
      - roas — shopify_revenue / meta_spend (capped at 999.99 for readability)
      - margin — shopify_revenue - meta_spend

Example (3 lines)
-----------------
>>> from cross_source_roas import reconcile
>>> table = reconcile("shopify_orders.csv", "meta_ads.csv")
>>> print(table)
"""

from __future__ import annotations

import pandas as pd
from pathlib import Path
from typing import Optional, Union


class ReconciliationTable:
    """Day-level reconciliation of Shopify revenue vs Meta Ads spend.

    Access columns: .shopify_revenue, .meta_spend, .roas, .margin
    """

    def __init__(self, df: pd.DataFrame):
        self._df = df

    @property
    def shopify_revenue(self) -> pd.Series:
        return self._df["shopify_revenue"]

    @property
    def meta_spend(self) -> pd.Series:
        return self._df["meta_spend"]

    @property
    def roas(self) -> pd.Series:
        return self._df["roas"]

    @property
    def margin(self) -> pd.Series:
        return self._df["margin"]

    @property
    def total_shopify_revenue(self) -> float:
        return self._df["shopify_revenue"].sum()

    @property
    def total_meta_spend(self) -> float:
        return self._df["meta_spend"].sum()

    @property
    def blended_roas(self) -> float:
        spend = self.total_meta_spend
        if spend == 0:
            return float("inf")
        return round(self.total_shopify_revenue / spend, 2)

    @property
    def total_margin(self) -> float:
        return self.total_shopify_revenue - self.total_meta_spend

    def to_dataframe(self) -> pd.DataFrame:
        """Return the underlying pandas DataFrame."""
        return self._df.copy()

    def to_csv(self, path: Union[str, Path]) -> None:
        """Write the reconciliation table to a CSV file."""
        self._df.to_csv(path, float_format="%.2f")

    def summary(self) -> str:
        """Return a human-readable summary string."""
        lines = [
            "=" * 58,
            "  Cross-Source ROAS Reconciliation Summary",
            "=" * 58,
            f"  Total Shopify Revenue:  ${self.total_shopify_revenue:>12,.2f}",
            f"  Total Meta Ads Spend:   ${self.total_meta_spend:>12,.2f}",
            f"  Blended ROAS:           {self.blended_roas:>16.2f}x",
            f"  Margin (Rev - Spend):   ${self.total_margin:>12,.2f}",
            f"  Days Reconciled:        {len(self._df):>16}",
            "=" * 58,
        ]
        return "\n".join(lines)

    def __repr__(self) -> str:
        return self._df.__repr__()

    def _repr_html_(self) -> str:
        return self._df._repr_html_()


def _parse_date_column(series: pd.Series, col_name: str) -> pd.Series:
    """Parse a date column, trying multiple common formats."""
    # Try ISO format first, then common US formats
    for fmt in (None, "%m/%d/%Y", "%m/%d/%y", "%d/%m/%Y", "%Y-%m-%d %H:%M:%S"):
        try:
            if fmt is None:
                return pd.to_datetime(series, errors="coerce")
            return pd.to_datetime(series, format=fmt, errors="coerce")
        except (ValueError, TypeError):
            continue
    return pd.to_datetime(series, errors="coerce")


def reconcile(
    shopify_csv: Union[str, Path],
    meta_ads_csv: Union[str, Path],
    shopify_date_col: str = "Created At",
    shopify_revenue_col: str = "Total",
    meta_date_col: str = "Date",
    meta_spend_col: str = "Spend",
    on: Optional[str] = None,
) -> ReconciliationTable:
    """Reconcile Shopify order revenue against Meta Ads spend by day.

    Parameters
    ----------
    shopify_csv : str or Path
        Path to Shopify orders export CSV.
    meta_ads_csv : str or Path
        Path to Meta Ads insights export CSV.
    shopify_date_col : str
        Column name for order date in the Shopify CSV. Default ``"Created At"``.
    shopify_revenue_col : str
        Column name for order total in the Shopify CSV. Default ``"Total"``.
    meta_date_col : str
        Column name for the ad date in the Meta CSV. Default ``"Date"``.
    meta_spend_col : str
        Column name for spend in the Meta CSV. Default ``"Spend"``.
    on : str, optional
        If provided, use this as the date column name for BOTH CSVs
        (a convenience shortcut).

    Returns
    -------
    ReconciliationTable
        Day-level table with columns: shopify_revenue, meta_spend, roas, margin.

    Examples
    --------
    >>> from cross_source_roas import reconcile
    >>> table = reconcile("shopify_orders.csv", "meta_ads.csv")
    >>> print(table.summary())
    """
    if on is not None:
        shopify_date_col = on
        meta_date_col = on

    # ── Load Shopify orders ──────────────────────────────────────────
    orders = pd.read_csv(shopify_csv)

    if shopify_date_col not in orders.columns:
        raise KeyError(
            f"Shopify CSV missing date column '{shopify_date_col}'. "
            f"Available columns: {list(orders.columns)}"
        )
    if shopify_revenue_col not in orders.columns:
        raise KeyError(
            f"Shopify CSV missing revenue column '{shopify_revenue_col}'. "
            f"Available columns: {list(orders.columns)}"
        )

    orders["_date"] = _parse_date_column(orders[shopify_date_col], shopify_date_col)
    orders["_revenue"] = pd.to_numeric(orders[shopify_revenue_col], errors="coerce").fillna(0)

    shopify_daily = (
        orders.groupby(orders["_date"].dt.date)["_revenue"]
        .sum()
        .reset_index()
    )
    shopify_daily.columns = ["date", "shopify_revenue"]

    # ── Load Meta Ads ─────────────────────────────────────────────────
    ads = pd.read_csv(meta_ads_csv)

    if meta_date_col not in ads.columns:
        raise KeyError(
            f"Meta Ads CSV missing date column '{meta_date_col}'. "
            f"Available columns: {list(ads.columns)}"
        )
    if meta_spend_col not in ads.columns:
        raise KeyError(
            f"Meta Ads CSV missing spend column '{meta_spend_col}'. "
            f"Available columns: {list(ads.columns)}"
        )

    ads["_date"] = _parse_date_column(ads[meta_date_col], meta_date_col)
    ads["_spend"] = pd.to_numeric(ads[meta_spend_col], errors="coerce").fillna(0)

    meta_daily = (
        ads.groupby(ads["_date"].dt.date)["_spend"]
        .sum()
        .reset_index()
    )
    meta_daily.columns = ["date", "meta_spend"]

    # ── Merge & compute metrics ───────────────────────────────────────
    merged = pd.merge(shopify_daily, meta_daily, on="date", how="outer")
    merged["shopify_revenue"] = merged["shopify_revenue"].fillna(0)
    merged["meta_spend"] = merged["meta_spend"].fillna(0)

    # ROAS: revenue / spend, capped for readability when spend is tiny
    merged["roas"] = (
        merged["shopify_revenue"]
        / merged["meta_spend"].replace(0, float("nan"))
    )
    merged["roas"] = merged["roas"].fillna(0).clip(upper=999.99).round(2)

    merged["margin"] = (merged["shopify_revenue"] - merged["meta_spend"]).round(2)

    merged = merged.sort_values("date").reset_index(drop=True)

    return ReconciliationTable(merged.set_index("date"))
