"""Row serialization helpers shared by domain scoring / projections.

Implementation lives in ``finance_ops.lib.serialize`` so agent tools can share
the same helper without importing the AR queue domain package.
"""

from __future__ import annotations

from finance_ops.lib.serialize import clean_row

__all__ = ["clean_row"]
