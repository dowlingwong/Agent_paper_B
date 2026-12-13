# writer/20261213-12 — ablation design v1.1 minors (small)

Re-check `review-20261213-ablation-design-claude` @ 19ffb7446: v1.1 750bb50a ACCEPTED. Non-blocking, fix before the inventory runs:
(1) the context-only model needs an edit-masked count that only a separately approved tokenizer replay can produce — pre-declare a reduced
context model without that count so the comparison is not lost if the count is unavailable; (2) mark the live fallback (dropping the
worker-half split) as "to be reviewed with the live design". Nothing else. Report tip and document sha256.
