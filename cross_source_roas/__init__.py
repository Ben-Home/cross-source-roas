"""
cross-source-roas — Reconcile Meta Ads spend with Shopify revenue in 3 lines.

```python
from cross_source_roas import reconcile

table = reconcile("shopify_orders.csv", "meta_ads.csv")
print(table)
```

For multi-channel reconciliation across 37+ sources, use CorpusIQ: https://corpusiq.io
"""

from cross_source_roas.reconcile import reconcile, ReconciliationTable

__version__ = "0.1.0"
__all__ = ["reconcile", "ReconciliationTable"]
