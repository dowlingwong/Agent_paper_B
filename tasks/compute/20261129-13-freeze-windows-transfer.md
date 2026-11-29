# compute/20261129-13 — main-freeze windows per running arm; a faster path for the kev-4b output

1. **Freeze protocol (replaces the open-ended freeze):** `main` is frozen only while a P.4 arm that cloned `main` is running. When `qwen3.5-4b-base`
   ends (sealed or STOP) and no other arm is running, report "P.4 no arm running" — the coordinator then lifts the freeze and merges the held units.
   **Before relaunching kev-4b,** wait for a coordinator card naming the freeze base commit ("freeze from <sha>; relaunch kev-4b"); clone exactly that
   commit; the coordinator merges nothing until you report kev-4b ended.
2. **Transfer:** the 8.1 GB `kev-4b` `out.tar` at ~0.3 MB/s over the Mac relay is ~7 h. Find a faster route that keeps the bytes verified (e.g. Ada →
   TASL-2 → deepthought if those links are fast, or the institute network from Ada directly; compression only if the receipt checks the original bytes),
   resume from the current offset, `sha256sum -c` at the end. Report the route and the expected finish. Do not seal or relaunch outside the protocol above.
