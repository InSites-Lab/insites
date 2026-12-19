# *InSites* for Google Gemini · v11.6

On Google Gemini, *InSites* comes in two editions of the same v11.6 specification. Use one **or** the other in a conversation, never both: two copies of the core rules can disagree.

| | Gemini Skill (recommended) | Single file (Gem / paste-in) |
|---|---|---|
| **What you load** | [`skill/SKILL.md`](skill/SKILL.md) (or packaged as [`downloads/insites-gemini-skill-v11.6.zip`](downloads/insites-gemini-skill-v11.6.zip)) uploaded once under **Customize → Skills** | [`V-11.6/InSites-gemini-v11.6.md`](V-11.6/InSites-gemini-v11.6.md), pasted into a Gem's instructions or at the start of a chat |
| **Status** | Development version built from the v11.6 modules (`atar-runtime@0.3.8`); not yet validated for formal assessments | Fallback for Google Workspace accounts still on Gems, or quick one-off chats |
| **Packaging** | Self-contained `SKILL.md` (`name: insites`, ~160K chars, well under Gemini's 500K limit) — avoids Gemini Web's `missing_files` bug on external `references/` files | Plain Markdown file (no YAML frontmatter) for Gems |
| **Start** | Upload documentation, invoke `/insites` (or `@insites`) and say **start** / **התחל הערכה** | Upload documentation and say **start** / **התחל הערכה** |
| **New versions** | Re-upload `SKILL.md` or the updated ZIP in **Customize → Skills** | Replace the Gem instructions by hand |

Both editions are generated from the same [`../modules/`](../modules/) as the Claude v11.6 editions and the ChatGPT Desktop plugin; only the packaging and Gemini platform adapters differ.

---

## Option 1 — Gemini Skill (recommended)

Works on **gemini.google.com** (and Gemini in Chrome / Gemini CLI / Antigravity where `SKILL.md` skills are supported).

1. **Download** [`skill/SKILL.md`](skill/SKILL.md) directly — or [`downloads/insites-gemini-skill-v11.6.zip`](downloads/insites-gemini-skill-v11.6.zip) if you prefer uploading a ZIP.
   - Everything is bundled inline inside `SKILL.md` (Stages 0–6, session report, vocabularies, image analysis, entity categories, continuity/resume capsule, Hebrew overlay, Knowledge Graph, Assessment Dashboard, Read-Assessment, Read-Collection, Collection Dashboard, standalone Stage Specification, and Claim Extractor) so Gemini never fails to resolve external `references/` files mid-session.
2. **Upload once in Gemini:**
   - Open [gemini.google.com](https://gemini.google.com/).
   - Go to **Customize → Skills → Create / Add skill → Upload**.
   - Select `SKILL.md` (or `insites-gemini-skill-v11.6.zip`) and save. Gemini registers the skill as **`insites`**.
3. **Start an assessment:**
   - Open a new conversation (one conversation per heritage site).
   - Upload your site documentation (PDF, DOCX, images, or text) with clear source names.
   - Type `/insites` (or `@insites`) followed by **`start`** (or **`begin assessment`**).
4. **Work stage by stage:**
   - Review Stage 0 (inventory, 8-row checklist, documentation profile, and data gaps) before typing **`continue`**.
   - Use **`expand`** for deeper analysis, **`go back to Stage N`** to revise, or **`save progress`** to generate a Resume Capsule before leaving a long session.
   - After Stage 5 or 6, request **`knowledge graph`** (`kg`) or **`dashboard`**, which open in **Gemini Canvas** using the pinned `atar-runtime@0.3.8` renderer.

### Other workflows included in the Skill

| Command | Workflow |
|---|---|
| `kg` / `knowledge graph` / `גרף ידע` | Interactive Knowledge Graph in Canvas (from approved findings) |
| `dashboard` / `דשבורד` | Interactive Assessment Dashboard in Canvas (with Report tab and AI Query copy-to-chat) |
| `read assessment` / `קריאת הערכה` | Analyze an uploaded completed assessment |
| `read collection` / `קריאת אוסף` | Analyze a multi-site collection (2+ assets) + optional Collection Dashboard |
| `spec` / `מפרט שלב N` | Generate a standalone editable stage specification in Canvas (without running the stage) |
| `extract claims` / `חלץ טענות` | Extract and classify substantive claims from a CBSA transcript |
| `audit` / `בדוק סימון` | Re-run the Per-Claim Epistemic Gate as a transparent self-check |

---

## Option 2 — Single file (Gems / Workspace fallback)

Use this if your Google Workspace account still uses **Gems** rather than **Skills**, or if you prefer pasting one file into a chat:

1. Open [gemini.google.com](https://gemini.google.com/) → **Gems → New Gem** (or start a new chat).
2. Paste [`V-11.6/InSites-gemini-v11.6.md`](V-11.6/InSites-gemini-v11.6.md) into the Gem's instructions.
3. Upload your heritage documents and type **`start`**.

*(The earlier standalone port [`V-11.4/InSites-CAA-GEM-v11.4.md`](V-11.4/InSites-CAA-GEM-v11.4.md) is kept for reference and is no longer updated.)*

---

## מדריך הפעלה מהיר בעברית

### אפשרות 1 — Gemini Skill (מומלץ)
1. הורידו את [`skill/SKILL.md`](skill/SKILL.md) (או את קובץ ה-ZIP [`downloads/insites-gemini-skill-v11.6.zip`](downloads/insites-gemini-skill-v11.6.zip)).
   - כל שלבי המפרט (0–6), התבניות, שכבת העברית והתוצרים ארוזים ישירות בתוך `SKILL.md` אחד עצמאי — כך נמנעת תקלת `missing_files` של גמיני בטעינת קובצי `references/` נפרדים.
2. היכנסו ל-`gemini.google.com` ← **התאמה אישית (Customize) ← מיומנויות (Skills) ← יצירה / העלאה (Upload)** ובחרו את הקובץ. המיומנות תירשם בשם **`insites`**.
3. פתחו שיחה חדשה (שיחה נפרדת לכל אתר מורשת), העלו את חומרי התיעוד וכתבו: **`/insites התחל הערכה`** (שפת הפלט נקבעת לפי השפה שבה אתם כותבים).
4. לאחר כל שלב המערכת עוצרת לביקורת מומחה: כתבו **`המשך`** כדי להתקדם, **`הרחב`** להעמקה, **`חזור לשלב N`** לתיקון, או **`שמור התקדמות`** לקבלת קפסולת המשך.
5. בסיום (או לפי בקשה מפורשת), ניתן לבקש **`גרף ידע`**, **`דשבורד`**, **`קריאת הערכה`**, **`קריאת אוסף`**, **`מפרט שלב N`** או **`חלץ טענות`**.
   - שלבי ההערכה (0–6) מוצגים כטקסט צ'אט רגיל; גרף הידע, הדשבורדים והמפרט העצמאי נפתחים ב-**Canvas**.

### אפשרות 2 — קובץ יחיד ל-Gem (לחשבונות שעדיין עובדים עם Gems)
1. פתחו Gem חדש ב-Gemini והדביקו בהוראות את הקובץ [`V-11.6/InSites-gemini-v11.6.md`](V-11.6/InSites-gemini-v11.6.md).
2. העלו מסמכי אתר וכתבו **`התחל הערכה`**.

### סימון אפיסטמי בשתי המהדורות
ללא סימון = מפורש במקורות · 〰️ = מוסק מ-2+ ראיות · 💭 = פרשנות הפתוחה לערעור. בדקו ציטוטים וערערו על מסקנות לא מבוססות.

---

## Source and build

Both Gemini editions are generated automatically — do not edit `skill/`, `downloads/`, or `V-11.6/InSites-gemini-v11.6.md` directly.

- **Methodology source:** [`../modules/`](../modules/) (v11.6, shared with Claude and ChatGPT).
- **Gemini adapter & templates:** [`../build/gemini-skill/`](../build/gemini-skill/) (vanilla-HTML `atar-runtime@0.3.8` Canvas shells, Gemini Canvas scope rules, and Hebrew chat RTL/bullet compatibility).
- **Rebuild command:**

```bash
node system/build/build.mjs --gemini
```

To rebuild both Claude and Gemini and verify module integrity:

```bash
node system/build/build.mjs --all --check
```
