"""Batch execution primitives for Papers B and C.

Public surface:
    manifest.load / manifest.validate  -- reviewed stage manifest
    Ledger                             -- durable, fenced stage ledger
    adapter.SyntheticAdapter / SubprocessAdapter / TmuxAdapter
    monitor.Monitor                    -- independent 60 s reconciliation loop
    receipts.*                         -- admission, receipt, charge, retry rules
    gpu.*                              -- GPU visibility/occupancy probe
"""
from . import adapter, gpu, manifest, monitor, receipts
from .ledger import Ledger, unit_key

__all__ = ["Ledger", "unit_key", "adapter", "gpu", "manifest", "monitor", "receipts"]
