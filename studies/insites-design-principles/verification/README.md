# Verification of the Ard el-Yahud recommendations analysis (`verification/`)

Supplementary independent verification conducted on 24 October 2026 of the counts, management clusters and conservation-approach classifications in the management and recommendations layer of the 28-record Ard el-Yahud collection analysis. (In the submitted manuscript, Section 4.3 and Figure 6 focus on the six significance premises in [`../collection/collection_insights.json`](../collection/collection_insights.json); this folder is retained as a supplementary audit of the recommendations layer.)

## Method

1. **Script recomputation (`recompute.json`):** Recomputed all 25 published counts (conservation approaches, threat categories and conservation principles) directly from the per-card records (0 discrepancies).
2. **Verbatim quote check:** Matched all 148 extracted quotes against the source card text by script (0 mismatches).
3. **Blind re-coding (`blind-coding-protocol.md`, `blind_coding.json`, `compare.json`):** A separate model agent in a fresh context received only the "conservation recommendations" text of the 28 privacy-gated cards (relabelled `C01`–`C28`, without pipeline tags) and independently classified conservation approaches, urgent stabilisation and pre-intervention documentation.

## Files

| File | Description |
|---|---|
| [`recommendations-tab-verification.en.md`](recommendations-tab-verification.en.md) | Full English verification report, findings table and limits |
| [`recommendations-tab-claims.csv`](recommendations-tab-claims.csv) | Machine-readable claim-by-claim audit table (11 checked claims) |
| [`blind-coding-protocol.md`](blind-coding-protocol.md) | Verbatim instruction and protocol given to the blind coder |
| [`blind_coding.json`](blind_coding.json) | Blind coder outputs for all 28 cards (`C01`–`C28`) with 148 verbatim Hebrew quotes |
| [`recompute.json`](recompute.json) | Exact script recomputation comparing published vs recomputed counts |
| [`compare.json`](compare.json) | Per-approach and per-card comparison between pipeline coding and blind coding (card identifiers relabelled `card_01`–`card_28`) |
