# Verifying the "Management and recommendations" tab

**Collection reading of 28 survey cards, Ard el-Yahud, Haifa** · checked 24 October 2026 · data only (no new assessment, no field data)

> **Bottom line.** The reading is sound at the level of the data: every count recomputes, every quote is verbatim, and the tags the paper relies on hold under independent coding. Its value lies at the level of the collection: it identifies needs the cards themselves do not recommend, such as preventive documentation, testimonies, statutory status and maintenance. Those proposals are the reading's own and must be marked as such (💭); the mark is what lets a reader tell what is inferred across the collection from what the cards say.

The question: does the tab say what the 28 cards say? Whether the cards are right about the sites needs outside records (see the Haifa verification sheet).

**How:** (A) every number in the tab recounted by script from the per-card records; (B) each sentence traced to the cards' recommendation text; (C) the recommendation approaches re-coded blind by a separate Claude Opus agent, from the recommendation text only and without the existing tags; (D) the results read by Claude (Opus 5.5) in the role of a heritage expert versed in CBSA and InSites. Counts are occurrences in the cards, not scores.

## 1. Findings

**The numbers hold.** All 25 counts in the tab recompute exactly. All 148 quotes of the blind coding are verbatim.

**The clusters show what the cards do not recommend.** Each management cluster is a synthesis: the reading groups sites by situation and states what the group needs. Set against the member cards, the gap is a finding about the cards.

| Cluster | What the reading proposes | Cards in the cluster that recommend it |
|---|---|---|
| Abandoned and decaying (11 cards, 9 sites) | stabilisation, documentation before intervention, new use | new use 11 · documentation 4 · immediate stabilisation 2 |
| Unreadable memory (7 cards) | collecting testimonies, signage separating the known from hypothesis | testimonies 0 · such signage 1 (Zahrat al-Sham) |
| In the midst of change (5 cards) | fixing the statutory status | 3 tagged, 2 in the recommendation text |

The tab and the paper attribute these proposals to the cards ("the shared step proposed", "the shared recommendations", "that call for"). They are the reading's, and should be marked as such (💭) so that a reader can tell what the collection adds from what the cards say.

**Documentation is recommended mostly where decay is already visible.** Cards that recommend documentation (tagged, or found by the blind coder to propose documenting before intervention):

| Condition (as recorded in the card) | Cards | Recommend documentation |
|---|---|---|
| Stable | 12 | 6 |
| Medium stability | 8 | 1 |
| Deteriorating | 6 | 5 |
| Dangerous | 2 | 0 (both propose stabilisation) |

In the medium band, where documentation would be preventive, it is almost absent. The tab, which counts the tag only, shows fewer (two instead of five among the deteriorating).

**Maintenance has no place in the matrix.** Nine cards propose a maintenance or monitoring plan, but the approach vocabulary has no such entry, so the condition × approach matrix cannot show it.

**Statutory status is mostly unrecorded.** Most cards do not state it. "A statutory threat in three cards, statutory protection recommended in seven" may describe the cards rather than the sites; only the authority's records can tell.

## 2. The paper, Section 4.3

| Sentence (short) | Note |
|---|---|
| "eleven cards on nine abandoned and decaying sites that call for reversible stabilisation and documentation before any intervention" | The count holds. The measures are the reading's proposal; 4 of the 11 cards recommend documentation. Suggest "for which the reading proposes…". |
| "five in the midst of change that call for statutory protection" | 3 of 5 |
| "documentation before loss is proposed for eight cards, none of them for the two sites at risk" | Holds as a count. Both at-risk cards propose stabilisation, which entails recording; the medium-stability band (1 of 8) is the sharper point. |
| "statutory threat named in three cards while statutory protection is recommended in seven" | Holds; see the status finding above. |

## 3. Approach tags: two independent codings

The pipeline coded from the whole card; the blind coder from the recommendation section only.

| Approach | Pipeline | Blind | Both |
|---|---|---|---|
| Preserve in situ | 26 | 27 | 25 |
| Adaptive reuse | 22 | 20 | 20 |
| Interpretation | 17 | 15 | 15 |
| Restoration | 14 | 19 | 14 |
| Community engagement | 13 | 10 | 8 |
| Documentation before loss | 8 | 12 | 8 |
| Statutory protection | 7 | 8 | 7 |
| Other | 6 | 20 | 6 |
| Further research | 4 | 4 | 4 |

Every documentation and statutory-protection tag the pipeline gave is confirmed; community engagement is the least stable. Most of the blind coder's "other" is maintenance plans and design around the site.

## 4. Limits

All coders are Claude models: independence here is of context, not of model or of person. Condition, status and threats are taken as the cards record them.

## 5. Files

`recommendations-tab-claims.csv` (one row per checked claim) · `recompute.json`, `blind_coding.json`, `compare.json`, `blind-coding-protocol.md` · source: `../collection/` (built 2 October 2026). All data files pass the pipeline's privacy-gate checks.
