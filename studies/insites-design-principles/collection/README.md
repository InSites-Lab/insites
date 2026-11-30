# Ard el-Yahud collection reading (`collection/`)

The evidence behind Section 4.3 and Figure 6 of the paper: a reading of 28 student survey records of 25 sites in and around Ard el-Yahud, Lower Haifa, made together to find what no single record says.

## Start here

| What | Open |
|---|---|
| **The collection reading.** The six significance premises against the survey records quoted for each (the matrix of Figure 6), and below it each premise with its evidence and counterevidence | [Neighbourhood tab (English)](https://alephplace.com/tec26/portfolio/#/final-card?analysis=district) |
| **The collection's knowledge graph.** A site surveyed by two groups appears once, with both readings attached | [Knowledge graph (English)](https://alephplace.com/tec26/portfolio/#/final-card?analysis=kg) |
| **How the reading was made** | [Method tab (English)](https://alephplace.com/tec26/portfolio/#/final-card?analysis=method), and the *InSites* skill the pipeline was adapted from, [`read-collection/SKILL.md`](../../../system/claude/plugin/skills/read-collection/SKILL.md) |
| **The 28 survey records themselves** (Hebrew) | [Survey records](https://alephplace.com/tec26/portfolio/#/final-card) |

Every tab also opens in Hebrew, at `#/final-card/he?analysis=` followed by the same tab name. The views are hosted on the course site; the data files below are the archived copy.

## From the paper to the evidence (Section 4.3)

| The paper says | Where to check it |
|---|---|
| 28 survey records, written by student groups in a 2026 heritage conservation course | [Survey records](https://alephplace.com/tec26/portfolio/#/final-card); reported with the students' consent, without names or group identifiers |
| The records were read together with an automated pipeline adapted from the Read-Collection skill | [`read-collection/SKILL.md`](../../../system/claude/plugin/skills/read-collection/SKILL.md); the steps under [How the reading was made](#how-the-reading-was-made) |
| Each extracted claim carried a direct quotation, verified by script against its record | Steps 2 and 3 below. The quotations are in the `evidence` of each premise: verbatim Hebrew in [`collection_insights.json`](collection_insights.json), and in [`collection_insights.en.json`](collection_insights.en.json) an English translation (`quote`) beside the Hebrew (`quote_he`). The validation script ran in the course's pipeline and is not archived here; any quotation can be checked against its record on the course site |
| Six premises, three inferred (〰️) and three interpretive (💭) | `significancePremises`, `p1`–`p6`, field `epistemic`, in either file; [Figure 6](../figures/fig6-premises-by-record.png) and [its source](../figures/fig6-premises-by-record.html); the [Neighbourhood tab](https://alephplace.com/tec26/portfolio/#/final-card?analysis=district) |
| Six records point to local variants of a central-hall house type; that the two communities shared one house type is an interpretive premise | Premise `p4`, "One building type that preceded the division": its six records in `sites`, its quotations in `evidence` |
| Each premise records its counterevidence, such as a later modernist layer that the shared house type does not explain | Field `counterEvidence`; for `p4`, the modernist layer |
| A site assessed by two groups, marked (2) in Figure 6, is represented once in the knowledge graph with both readings | The three pairs in [`crosstabs.json`](crosstabs.json), `sites.sharedSiteGroups` (`card_01`/`card_26`, `card_02`/`card_23`, `card_04`/`card_06`); one site node for each pair in [`kg_data.json`](kg_data.json), whose labels are in Hebrew; the [Knowledge graph tab](https://alephplace.com/tec26/portfolio/#/final-card?analysis=kg) in English |

## How the reading was made

The steps of [`method.json`](method.json), which records them in Hebrew, as the [Method tab](https://alephplace.com/tec26/portfolio/#/final-card?analysis=method) gives them in English:

| Step | Done by |
|---|---|
| 1. Export without identifying details | Script |
| 2. Extraction of one entry per survey record, in the record's own terms, with a verbatim quotation for every claim | Claude Opus |
| 3. Validation of the schema and quotations against the survey record's text | Script |
| 4. Counts and cross-tabulations | Script |
| 5. Collection synthesis: themes, premises, management clusters | Claude Fable, and a separate adversarial review |
| 6. Learning insights from aggregates only, and teaching-team insights from the interim feedback | Claude Fable, and human review |
| 7. Privacy gate | Script |

Source snapshot of 30 September 2026; built on 2 October 2026.

## Files

| File | Description |
|---|---|
| [`collection_insights.en.json`](collection_insights.en.json) | The collection-level synthesis in English: narrative reading, patterns, documentation gaps, 8 themes, the 6 significance premises (`inferred` or `interpretive`, each with its evidence and counterevidence), 5 management clusters. Every quotation keeps its Hebrew original |
| [`collection_insights.json`](collection_insights.json) | The same synthesis in Hebrew, the language of the records, with the verbatim quotations |
| [`kg_data.json`](kg_data.json) | Knowledge Graph data (104 nodes across 8 entity types, 419 edges across 8 relation types, and node-level epistemic status: 81 `sourced`, 23 `inferred`) |
| [`crosstabs.json`](crosstabs.json) | Machine-readable occurrence counts across the 28 records: physical condition, historical periods, typology, cultural values (explicit and implied), shared sites and conservation approaches |
| [`method.json`](method.json) | Pipeline steps (in Hebrew), source snapshot date (`2026-09-30`), build date (`2026-10-02`) and privacy-gate exclusions |

## De-identification

The source pipeline passed a privacy gate stripping student names, grades, private chat links and attached files. In this archived copy, internal group tokens (`group_01`–`group_28`) are relabelled to neutral card identifiers (`card_01`–`card_28`, corresponding 1-to-1 with `C01`–`C28` in [`../verification/blind_coding.json`](../verification/blind_coding.json)).

## Not part of Section 4.3

[`../verification/`](../verification/README.md) is a supplementary audit of the collection's management and recommendations layer. The paper does not cite it; Section 4.3 and Figure 6 rest on the premises above.
