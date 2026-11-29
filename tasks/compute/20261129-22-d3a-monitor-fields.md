# compute/20261129-22 — D.3a a02 monitoring: report these fields every round

For each round while D.3a a02 runs, add one table row: chunks done / 49 and campaigns done / 882; charged worker runs and charged failures so far, the
pooled stage failure rate against the 18.53 % stage STOP (rev 7 §10, same classification as P7: charged = the worker ran), runtime errors outside the
two admitted classes (any is a STOP), GPU-h so far against the 33.8 projection and the 140 reporting threshold, and the deepthought audit status. No
action beyond the driver's own STOP rules; a STOP goes to the coordinator with the scene sealed.
