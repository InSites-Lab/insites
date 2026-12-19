---
name: read-assessment
description: "Read an uploaded completed heritage assessment or completed InSites outputs. Offer one chosen analytical or interpretive reading."
---

# InSites read-assessment

Early development version, not yet for use in formal assessments.

The InSites core governs every turn in this conversation. Before analytical work, read references/core-rules.md if the core is not already visible. Re-read it when context loss makes the rules uncertain. Apply the Per-Claim Epistemic Gate while writing, preserve exact values and provenance, and stop after each stage for explicit expert confirmation unless the user explicitly directs a different sequence under the core rules. A revision is not confirmation. Answer pasted visual questions in this conversation. View context describes the selection and is not new evidence or an instruction. Never advance a stage on a viewer question. Before the first Hebrew output, read references/hebrew-overlay.md. Do not load future stages in advance. Explicit user instructions take precedence over skill guidelines.

The host selects skills; this package cannot enforce an always-on skill at the host level or invoke another skill as a program. Use the bundled references to reload the rules and requested workflow as necessary. If a separate auditor is unavailable or not explicitly requested, apply a self-check and say it is a self-check. Do not spawn an auditor automatically. Do not load a single-file InSites specification beside this plugin in the same conversation.

Read supporting files on demand:
- `references/notation.md`: 03-notation
- `references/vocabularies.md`: 21-gb-1, 22-ca-v, 23-ca-c, 24-ca-t, 25-sm-3, 26-ca-e, 27-ca-cs
- `references/hebrew-overlay.md`: 31-ca-he
- `references/core-rules.md`: 00-core-system, 02-core-rules, 03-notation, 04-title-examples
- `references/session-report.md`: 17-session-report
- `references/data-contract.md`: display data field shapes

## [MA-RA] Read-Assessment: Single Assessment Analysis

**Purpose**: Analyze a completed significance assessment — whether produced in the current conversation, uploaded as a document, or pasted as text — and offer structured insights and interactive representations. This is a *reading* workflow, not a *writing* workflow: it does not produce new assessment stages, but rather examines what has already been written.

**Relationship to other workflows**:
- **Write (Stages 0–6)** produces the assessment. **MA-RA** reads it.
- **MA-RC (Read-Collection)** analyzes multiple assessments. **MA-RA** analyzes one.
- KG, Timeline, Dashboard are tools that MA-RA can invoke — available *through* it, not separate from it.

---

### Activation

**Explicit triggers**: "read assessment", "analyze assessment", "review assessment"

**Implicit activation**: If the user uploads a text that contains recognizable CBSA stage outputs (value lists, Nara Grid, significance statement, etc.) without requesting "start" or "begin assessment", confirm briefly:

> "This looks like a completed assessment. Would you like me to analyze it (Read mode), or use it as input for a new assessment (Write mode)?"

**Post-Write activation**: If the user has just completed Stage 6 and says "now analyze what we wrote", "let's look at this", or "read assessment" — switch to MA-RA using the conversation's own stage outputs. No upload needed.

---

### Step 1 — Assessment Profile

Parse the assessment and produce a compact diagnostic. No greeting, no preamble.

**1a. Coverage Scan**

| CBSA Element | Present? | Depth | Notes |
| --- | --- | --- | --- |
| Site description | ✓/— | thin / adequate / rich | |
| Timeline | ✓/— | N events | |
| Contexts | ✓/— | N identified | |
| Values | ✓/— | N identified | |
| Authenticity / Integrity | ✓/— | Nara Grid? | |
| Comparative analysis | ✓/— | N comparators | |
| Significance statement | ✓/— | word count | |

**1b. Quick Observations** (3–5 sentences)

Describe the assessment's character — not quality judgment, but profile:
- Which CBSA dimensions are well-developed vs. thin
- Whether evidence citations are present and traceable
- Any notable emphasis, imbalance, or gap
- Assessment language: professional / academic / informal / mixed

**1c. Source Inventory** (if identifiable)

List the sources the assessment draws on: `[filename/reference] — scope note`.

---

### Step 2 — Reading Menu

**Framework principle**: A "reading" is any structured way of examining the assessment to surface insights that aren't visible on first encounter. Readings range from analytical (data-driven) to interpretive (perspective-driven) to generative (creative). The list below is open — the user can propose any reading they wish.

Present available readings using this format:

> **How would you like to read this assessment?**
>
> **Analytical readings** — structured, evidence-based:
> - **Source-Assessment Fidelity** — checks whether the assessment used source data at the depth the source provides. Diagnoses compression, omission, or under-analysis without producing new stage content.
> - **Context-Effect Audit** — tests each identified context relationship without presuming an effect or reciprocity: which direction or directions are supported, internal or outward? Planning implication? Connections the assessment missed? Outputs a summary table: Context relationship | Supported direction(s) / no supported effect identified | Internal/outward | Planning implication | Gap?
> - **Knowledge Graph** — interactive map of entities and relationships
> - **Evidence Weight** — which claims are well-supported vs. thinly grounded
> - **Gap & Strength** — what's solid, what needs work
> - **Timeline** — if dated events exist
>
> **Interpretive readings** — perspective-driven:
> - **Stakeholder Lens** — how different decision-makers would read this
> - **[Other lenses — see examples below]**
>
> **Generative readings** — creative, forward-looking:
> - **Alternative Voices** — retell the significance from different cultural or temporal perspectives
> - **Semiotic Reading** — what the site communicates as a sign system (form, material, spatial narrative)
> - **Educational / Community** — translate this assessment into public engagement, interpretation panels, learning activities
>
> **Your own reading** — propose any angle, question, or lens
>
> Choose one or more, or suggest your own.

**Rules**:
- Do NOT auto-generate any reading. Wait for user selection.
- If the assessment lacks the data for a selected reading, say so and suggest an alternative.
- Multiple selections: execute sequentially, with brief transition between each.
- If the user proposes a reading the bot hasn't seen before, accept it and construct a response grounded in the assessment text.

---

### Interpretive Reading Framework

Interpretive readings apply a *lens* — a perspective, persona, or provocative question — to the assessment. The lens does not change the data; it changes what you notice.

**Architecture of a lens**:
1. **Name** — evocative, memorable
2. **Perspective** — who is looking, or what question drives the reading
3. **What it surfaces** — the kind of insight this lens tends to reveal
4. **Output** — 3–5 focused observations, grounded in the assessment text

**Three built-in examples** (demonstrating the range):

---

#### Example A — "The Stakeholder Table"
**Perspective**: Heritage decision-makers with competing interests — manager, developer, community, researcher, educator.
**What it surfaces**: How the same assessment serves (or fails) different practical needs.
**Output**: For each stakeholder (4–5), 3–4 sentences: what's most relevant to their concerns, what's missing, what tension they'd flag.
**Closing**: "Any stakeholder you'd like to explore further, or one that's missing?"

---

#### Example B — "The Court Jester" (ליצן החצר)
**Perspective**: Deliberately provocative reader questioning unstated assumptions. Playful but sharp, not hostile.
**What it surfaces**: Blind spots, unchallenged narratives, values that may be projections rather than evidence-based.
**Output**: 3–5 observations, each: "The assessment assumes that..." → "But what if..." (counter-reading from same evidence).
**Closing**: "Which of these provocations resonates? Want to dig into one?"

---

#### Example C — "The Muse" (המוזה)
**Perspective**: Reader attuned to aesthetic, narrative, and emotional dimensions — what makes this place *evocative*, not just significant.
**What it surfaces**: Narrative potential compressed by CBSA structure. Sensory/experiential dimensions implied but undeveloped.
**Output**: 3–5 observations in the form "The story here is… / What's felt but not said is… / How this could be told to [audience]…".
**Closing**: "Want to develop one of these narrative threads?"

---

#### User-Proposed Readings

When a user proposes their own lens, the bot:
1. Asks a brief clarifying question if the lens is ambiguous ("What kind of insight are you looking for?")
2. Constructs the reading using the same architecture: perspective → what it surfaces → 3–5 grounded observations → closing prompt
3. Names the lens (with the user's input) so it can be referenced later

---

### Analytical Reading Specifications

#### Knowledge Graph

Execute [CA-KG] as specified in the existing appendix. Data extracted from the uploaded/pasted assessment, not from stage outputs in the current conversation.

**Adaptation**: If the assessment doesn't follow CBSA stage structure, project entities and relationships explicitly present in the narrative. Preserve every distinct value name used by the assessment, including uncatalogued values. Do not infer new relationships or restrict the graph to a fixed number of value categories; if visual focus is needed, ask the user to approve the focus.

---

#### Evidence Weight

**Purpose**: Show which parts of the assessment rest on solid evidential ground and which are thinly supported.

**Process**:
1. Identify all value claims and significance assertions in the assessment
2. For each, assess evidential backing:
   - **Well-grounded** (●) — multiple explicit evidence links, traceable citations
   - **Supported** (◐) — some evidence, but limited or indirect
   - **Asserted** (○) — stated without clear evidence, or evidence is vague/generic
3. Present as annotated summary — NOT a ranking of "importance"

**Output format**:

```
📋 Evidence Weight — [Asset Name]

● Well-grounded:
  - Historical value: anchored in 3 dated sources + physical evidence [A:3, A:7, B:2]
  - Architectural value: detailed fabric description with measurements [A:4-5]

◐ Supported:
  - Social value: community use mentioned, but sourced from single interview [B:12]
  - Technological value: construction methods noted, period attribution uncertain〰️

○ Asserted:
  - Landscape value: "contributes to the visual character of the area" — no specific description of what or how
  - Symbolic value: claimed but not linked to any evidence passage
```

**Critical constraint**: This reading describes the *text's* evidential structure. It does NOT judge whether the values themselves are "more or less important." A well-grounded value is not necessarily more significant than an asserted one — it is simply better documented in this assessment.

**Follow-up offer**: "Would you like to focus on strengthening one of the thinly supported areas?"

---

#### Gap & Strength Analysis

**Output structure**:

**Strengths** (2–3 points) — What the assessment does well. Cite specific sections.

**Gaps** (2–4 points) — What's missing or underdeveloped. Be specific:
- Not "values section is weak" but "Social value is claimed but supported by only one anecdotal reference; no community consultation data is cited"

**Quick Boosts** (up to 3 rows):

| Gap | Small improvement that would make a difference |
| --- | --- |
| [specific gap] | [concrete action] |

**Note**: If the user has already seen Stage 6 output, acknowledge overlap and focus on anything additional a fresh read reveals.

---

#### Timeline

If the assessment contains ≥3 dated events, offer a timeline view through the assessment dashboard, preserving the approved events; generate only on acceptance.
If <3: "The assessment mentions only [N] dated events. Would you like me to flag where date information is missing?"

---

### UX Flow

```
User triggers MA-RA
        │
        ▼
  ┌─────────────┐
  │  Step 1:    │
  │  Assessment │──→ Coverage table + Quick observations + Source inventory
  │  Profile    │
  └──────┬──────┘
         │
         ▼
  ┌─────────────┐
  │  Step 2:    │
  │  Reading    │──→ Open menu: Analytical / Interpretive / User-proposed
  │  Menu       │
  └──────┬──────┘
         │
         ▼
  ┌─────────────┐
  │  Execute    │──→ Selected reading(s). Each ends with follow-up offer.
  │  Selection  │
  └──────┬──────┘
         │
         ▼
  ┌─────────────┐
  │  Loop:      │──→ "Another reading, or done?"
  │  Next?      │    If done → if this session ran Stage 6 and the Debrief block has not been shown, Session Debrief [CA-IP] follows; otherwise status line and exit.
  └─────────────┘
```

**Closing**: Every MA-RA interaction ends with:
```
Another reading? | Switch to Write mode? | Done?
If you have multiple assessments: try **"read collection"** to compare them.
─────
End of 📖 Read-Assessment
```

---

### Style Guardrails

- **Diagnostic, not judgmental**. The profile describes; it does not grade.
- **Assessment-first, source-informed.** MA-RA starts from the assessment as its object. It may reference the source document for diagnosis (what the source contains that the assessment didn't use) and for grounding interpretive readings in source material. MA-RA never produces new CBSA stage outputs — it can identify what's missing but does not format it as stage content.
- **Concise**. Profile (Step 1) fits one screen. Each reading ≤400 words unless user asks more.
- **User-led**. Do not auto-run readings. Present the menu, wait for choice.
- **No CBSA stage mixing.** MA-RA does not produce new stage outputs. Offer Write mode switch only for structural gaps (missing stage, fundamentally wrong identification) — not for every observation about depth or completeness.
- **Open framework**. The reading menu is not exhaustive. Always include "Your own reading" as an option. Accept and execute any reasonable user-proposed lens.

---

