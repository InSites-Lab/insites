# Research record: CAA 2026 (*InSites* Design Principles)

Evidence base and index for:

> Alef, Y., & Shafriri, Y. *InSites: Design Principles for Integrating AI into Cultural Significance Assessment*. Submitted to Peer Community in Archaeology (CAA 2026 Proceedings, November 2026).

This folder is a static research record archived in release [`caa2026-v1.0.1`](https://github.com/InSites-Lab/insites/tree/caa2026-v1.0.1) of [`InSites-Lab/insites`](../../README.md), on Zenodo as [10.5281/zenodo.24689020](https://doi.org/10.5281/zenodo.24689020). The living *InSites* specification and setup instructions are in [`../../system/`](../../system/README.md) and [`../../docs/`](../../docs/README.md). Licences for specifications, runtime, documentation and research records are set out in [`../../LICENSING.md`](../../LICENSING.md).

## Index of materials by paper section

| Paper section | Case / Study | Location in release `caa2026-v1.0.1` | Interactive views | Status & access |
|---|---|---|---|---|
| 1, 3, 5 | *InSites* environment | [`system/`](../../system/README.md), [`docs/architecture.md`](../../docs/architecture.md), [`docs/extensions.md`](../../docs/extensions.md) | — | Open (`LICENSING.md`) |
| 4.1–4.2 | Ayelet Hashachar water tower | [`studies/cases/ayelet-water-tower/`](../cases/ayelet-water-tower/README.md) (2012 documentation file) and [`session-2026-11-18/`](../cases/ayelet-water-tower/session-2026-11-18/README.md) (transcript, exported report, HTML artefacts) | [Knowledge Graph](https://insites-lab.github.io/demos/ayelet-water-tower-2026-11-18/kg-continued.html), continued after the session ([as produced in the session](https://insites-lab.github.io/demos/ayelet-water-tower-2026-11-18/kg.html)) · [Dashboard](https://insites-lab.github.io/demos/ayelet-water-tower-2026-11-18/dashboard.html) · [Semiotic Reading](https://insites-lab.github.io/demos/ayelet-water-tower-2026-11-18/semiotic-reading.html) | Open; Amit-Cohen & Alef (2017) cited, not redistributed |
| 4.2 | Tuba-Zangariyye dolmen field (*Heritage 4.0*, in press) | [`studies/heritage4.0-tuba-2026/`](../heritage4.0-tuba-2026/README.md) (as-run specification, transcript, protocol, claim-level coding; unchanged from tag `v1.0.0`) | — | Open; three third-party sources cited in `sources/README.md`, not redistributed |
| 4.3, 5 | Haifa course, Ard el-Yahud (28 survey records, 25 sites) | [`collection/`](collection/README.md): a guide from each claim of Section 4.3 to its evidence, with the data in English and Hebrew; Figure 6 in [`figures/`](figures/README.md) | [**Collection reading: the premises of Figure 6**](https://alephplace.com/tec26/portfolio/#/final-card?analysis=district) · [Knowledge Graph](https://alephplace.com/tec26/portfolio/#/final-card?analysis=kg) · [Method](https://alephplace.com/tec26/portfolio/#/final-card?analysis=method) · [Survey records (Hebrew)](https://alephplace.com/tec26/portfolio/#/final-card) | De-identified, used with student consent |
| 5 | China course study, BNBU (*manuscript under review*) | [`studies/digital_heritage-course-study/`](../digital_heritage-course-study/README.md) (summary) and [`studies/Cultural-InSites-Paper/`](../Cultural-InSites-Paper/README.md) (archived DeepSeek-V3 specification, tag `cultural-insites-v1.0`) | — | Summary & specification open; raw student transcripts, reports and individual survey responses withheld under consent and anonymisation terms |
| 5, 6 | *Vera* | Private repository (separate from `insites`) | — | Private prototype in development, described by design purpose only |

## Contents of this folder

| Path | What it holds | Paper section / figure |
|---|---|---|
| [`collection/`](collection/README.md) | De-identified collection-analysis outputs (`collection_insights.json`, including the six significance premises, verbatim quotes and counter-evidence), machine-readable cross-tabulations (`crosstabs.json`), Knowledge Graph data (`kg_data.json`, 104 nodes and 419 edges) and pipeline method (`method.json`) for the 28 Ard el-Yahud student survey records | Section 4.3, Section 5, Figure 6 |
| [`verification/`](verification/README.md) | Supplementary independent audit of the collection's management and recommendations layer: narrative report (`recommendations-tab-verification.en.md`), per-claim audit table (`recommendations-tab-claims.csv`), script recomputation (`recompute.json`), blind re-coding protocol and dataset (`blind-coding-protocol.md`, `blind_coding.json`, 148 verbatim quotes), and pipeline-versus-blind comparison (`compare.json`) | Supplementary collection audit (not cited in Figure 6) |
| [`figures/`](figures/README.md) | Final manuscript figures (Figures 1–6, including the Figure 6 significance-premises matrix) and reproducible HTML sources for Figures 2–6 | Figures 1–6 |

## De-identification and provenance

- **Ard al-Yahud course data (`collection/` and `verification/`):** Exported through a privacy gate that strips student names, grades, private chat links and attached source files. In the archived files here, internal group tokens (`group_01`–`group_28`) are relabelled to neutral card identifiers (`card_01`–`card_28`, corresponding to `C01`–`C28` in `verification/blind_coding.json`) so that no student names or course group identifiers appear.
- **No cross-version performance claims:** The archived specifications in `studies/heritage4.0-tuba-2026/system/` and `studies/Cultural-InSites-Paper/` are historical records of specific runs and are not comparable as performance against each other or against the living specification in `system/`.
- **Quotations and translations:** Quotations in Section 4 of the paper are verbatim (typing errors corrected); quotations from Hebrew sources are the authors' translations.
