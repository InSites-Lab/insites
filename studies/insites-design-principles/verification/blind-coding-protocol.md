# Blind re-coding protocol (24 October 2026)

**Coder:** a separate Claude Opus agent with a fresh context. It received one file, the full "conservation recommendations" section of each of the 28 cards from the privacy-gated export (`cards_public.json`), relabelled C01–C28, with no tags. It was told not to open any other file.

**Instruction (as given):**

> For each card, decide which of these recommendation approaches the text actually proposes for this site. A card may propose several. Tag an approach only when the text proposes it as an action for the site (not when it merely mentions the word, describes the past, or lists it as a general principle with no action attached).
>
> - preserve-in-situ: keep the fabric/building in place, conserve what exists
> - adaptive-reuse: give the building a new or changed use
> - restoration: repair/rehabilitate/reconstruct fabric or elements (incl. structural strengthening, stabilisation)
> - document-before-loss: documentation, survey, measured drawing, photogrammetry, conservation file BEFORE intervention or loss
> - interpretation: signage, exhibition, storytelling, presenting the site's history/meaning to the public
> - protection-regulation: statutory designation, planning rules, building restrictions, legal protection
> - community-engagement: involving or supporting a community/users, collecting testimonies, participatory activity
> - further-research: further historical/archival/physical research proposed
> - other: a proposed action that fits none of the above (say what in `note`)
>
> For every approach you tag, give one verbatim quote from that card's text (4–25 words, one contiguous span). Also answer per card, each with a verbatim quote or null: `stabilisationFirst` (does the text propose immediate/urgent stabilisation or securing of the structure?) and `documentationBeforeIntervention` (does the text propose documenting or surveying the site before intervening, in any wording?).

**Differences from the pipeline's coding:** the pipeline coded from the whole card and had the token list without glosses; the blind coder had the recommendations section only, with the one-line glosses above.

**Checks:** every quote was matched against the card text by script (148 quotes, 0 mismatches). The three data files pass the pipeline's privacy-gate checks (`privacy_gate.py` logic run over this folder: 0 errors). Comparison in `compare.json`.
