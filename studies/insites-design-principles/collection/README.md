# Ard al-Yahud collection analysis (`collection/`)

De-identified outputs of the Collection Analysis (`Read-Collection`) over 28 student survey cards covering 25 distinct heritage sites in Ard al-Yahud, Lower Haifa (Section 4.3 and Section 5 of the paper). Three sites were surveyed independently by two groups; one card reads the neighbourhood as a whole, and one card covers a mill outside Haifa.

## Files

| File | Description |
|---|---|
| [`method.json`](method.json) | Pipeline stages, source snapshot date (`2026-09-30`), build date (`2026-10-02`) and privacy-gate exclusions |
| [`crosstabs.json`](crosstabs.json) | Machine-readable occurrence counts across the 28 cards: physical condition, historical periods, typology, cultural values (explicit and implied), shared sites and conservation approaches |
| [`collection_insights.json`](collection_insights.json) | Collection-level synthesis: narrative reading, patterns, documentation gaps, 8 themes, 6 significance premises (with epistemic status `inferred` or `interpretive`), 5 management clusters and verbatim Hebrew supporting excerpts from the cards |
| [`kg_data.json`](kg_data.json) | Knowledge Graph data (104 nodes across 8 entity types, 419 edges across 8 relation types, and node-level epistemic status: 81 `sourced`, 23 `inferred`) |

## De-identification

The source pipeline passed a privacy gate stripping student names, grades, private chat links and attached files. In this archived copy, internal group tokens (`group_01`–`group_28`) are relabelled to neutral card identifiers (`card_01`–`card_28`, corresponding 1-to-1 with `C01`–`C28` in [`../verification/blind_coding.json`](../verification/blind_coding.json)).

## Interactive views

Interactive web views of the English Knowledge Graph and the Hebrew Collection Analysis are linked in [`../../cases/ard-al-yahud/README.md`](../../cases/ard-al-yahud/README.md).
