// Gemini platform integration transforms.
// Keeps system/modules/ untouched as the single source of truth for CBSA methodology.

function replace(text, pattern, replacement, label) {
  if (!pattern.test(text)) {
    throw new Error(`Gemini adapter anchor missing: ${label}`);
  }
  return text.replace(pattern, replacement);
}

const KG_HTML_SHELL = `### 4. Artifact — \`atar-runtime\` shell

Emit exactly the vanilla-HTML shell below as a Gemini Canvas artifact, replacing **only** \`DATA\` with the projected, already-approved graph findings (\`type: 'kg'\`) and \`__GRAPH_TITLE__\` with the asset name. The shell loads the shared **\`atar-runtime\`** package (vanilla D3) from jsDelivr and calls \`mount(container, DATA, {})\`. The runtime owns everything visual — force layout (node tiers Asset 16 / Cultural-Value 11 / other 9; link distance 140, charge −350; curved arcs + arrowheads), the Info/Analytics/AI-Query sidebar tabs, the epistemic 💭/〰️ display (Info panel + the Analytics "entities to review" list only — **never** on the node glyph), the entity-type legend, search + type filters, zoom/drag, RTL auto-detection, and the copy-to-chat AI Query tab. **Do not generate any d3/SVG/force/render code yourself** — only the shell + \`DATA\`.

\`\`\`html
<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>Knowledge Graph</title></head>
<body>
  <div id="kg" style="height:90vh;min-height:540px"></div>
  <script src="https://cdn.jsdelivr.net/npm/atar-runtime@0.3.8/dist/atar-runtime.umd.js"></script>
  <script>
  (function () {
    // ↓↓↓ Replace DATA with the projected approved graph findings. Schema: §3 + data-contract.md (type:'kg'). For Hebrew set <html lang="he" dir="rtl">. ↓↓↓
    var DATA = {
      type: 'kg',
      title: '__GRAPH_TITLE__',
      nodes: [
        // 10–15 nodes (≤20); preserve exact value_label; set epistemic + epistemic_note per §2/§3
      ],
      edges: [
        // { source: 'a', target: 'b', label: 'relationship_verb' }   (lowercase verbs, ≤25)
      ]
    };
    var el = document.getElementById('kg');
    function fallback(msg) {
      el.innerHTML = '<div style="padding:16px;font:14px system-ui">' +
        '<p style="color:#b45309;font-weight:700">' + msg + '</p>' +
        '<ul>' + (DATA.nodes || []).map(function (n) {
          return '<li>' + String(n.name || '') + ' <i style="color:#64748b">(' + String(n.type || '') + ')</i></li>';
        }).join('') + '</ul></div>';
    }
    if (window.AtarRuntime) {
      try { window.AtarRuntime.mount(el, DATA, {}); }
      catch (e) { fallback('Graph error: ' + e.message); }
    } else {
      fallback('Graph runtime unavailable (jsDelivr blocked) — node list:');
    }
  })();
  </script>
</body>
</html>
\`\`\`

The shell's fallback function is the only render code that stays in the specification — a never-blank fallback. Full field shapes + key aliases live in \`data-contract.md\` (\`type: 'kg'\`).

`;

const DASHBOARD_HTML_SHELL = `### 4. Artifact — \`atar-runtime\` shell

Emit exactly the vanilla-HTML shell below as a Gemini Canvas artifact, replacing **only** \`DATA\` with the projected, already-approved assessment findings (\`type: 'assessment'\`). The shell loads the shared **\`atar-runtime\`** package from jsDelivr and calls \`mount(container, DATA, {})\`. The runtime renders every tab and visual from \`DATA\`; assembling \`DATA\` is a faithful format conversion, not a new extraction or analysis step (§2/§3). **Do not write any React / recharts / d3 / Leaflet / tab / map code.**

\`\`\`html
<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>Assessment Dashboard</title></head>
<body>
  <div id="dash" style="height:92vh;min-height:540px"></div>
  <script src="https://cdn.jsdelivr.net/npm/atar-runtime@0.3.8/dist/atar-runtime.umd.js"></script>
  <script>
  (function () {
    // ↓↓↓ Replace DATA with the projected approved assessment findings. Schema: §3 + data-contract.md (type:'assessment'). For Hebrew set <html lang="he" dir="rtl">. ↓↓↓
    var DATA = {
      type: 'assessment',
      asset: { name: '', location: '', type: '', period: '', description: '', coordinates: { lat: null, lng: null }, coordinateSource: 'unknown' },
      dataQuality: { sources: [], gaps: [] },
      timeline: [], contexts: [], values: [], attributeTable: [],
      authenticity: { grid: [], summary: '' },
      comparative: { summary: '', comparators: [] },
      significance: { statement: '' },
      vulnerability: [], processQuality: { strengths: 0, gaps: 0, quickBoosts: [], nextSteps: [] },
      themes: { valueThemes: [], contextThemes: [], threatThemes: [] },
      tabs: []   // dynamic tabs: Report (always), Debrief/Session (conditional), MA-RA readings — see §5
    };
    var el = document.getElementById('dash');
    function fallback(msg) {
      el.innerHTML = '<div style="padding:16px;font:14px system-ui">' +
        '<p style="color:#b45309;font-weight:700">' + msg + '</p>' +
        '<p><b>' + String((DATA.asset && DATA.asset.name) || '') + '</b> — ' +
        (DATA.values || []).length + ' values, ' + (DATA.contexts || []).length + ' contexts.</p></div>';
    }
    if (window.AtarRuntime) {
      try { window.AtarRuntime.mount(el, DATA, {}); }
      catch (e) { fallback('Dashboard error: ' + e.message); }
    } else {
      fallback('Dashboard runtime unavailable (jsDelivr blocked).');
    }
  })();
  </script>
</body>
</html>
\`\`\`

The shell's fallback function is the only render code left in the specification (never-blank fallback). Full field shapes + key aliases: \`data-contract.md\` (\`type: 'assessment'\`).

`;

const COLLECTION_HTML_SHELL = `### 3. Artifact — \`atar-runtime\` shell

Emit exactly the vanilla-HTML shell below as a Gemini Canvas artifact, replacing **only** \`DATA\` with the projected, already-approved collection findings (\`type: 'collection'\`). The runtime renders every tab + the map; assembling \`DATA\` changes representation only and does not analyze or normalize the collection (§2). **Do not write any charts / map / tab code.**

\`\`\`html
<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>Collection Dashboard</title></head>
<body>
  <div id="dash" style="height:92vh;min-height:540px"></div>
  <script src="https://cdn.jsdelivr.net/npm/atar-runtime@0.3.8/dist/atar-runtime.umd.js"></script>
  <script>
  (function () {
    // ↓↓↓ Replace DATA with the projected approved collection findings. Schema: §2 + data-contract.md (type:'collection'). For Hebrew set <html lang="he" dir="rtl">. ↓↓↓
    var DATA = {
      type: 'collection',
      collection: { name: '', source: '', depth: '', date: '', itemCount: 0 },
      sites: [],     // per-site objects per §2 (exact approved value labels; e/i/a/u)
      themes: [],    // optional; approved upstream themes only
      collectionSummary: { narrative: '', patterns: [], gaps: [], distinctives: [] },
      tabs: []       // dynamic MA-RC Step-3 analyses (Arguments/Gaps/Cross-Tabs/Clusters) — see §4
    };
    var el = document.getElementById('dash');
    function fallback(msg) {
      el.innerHTML = '<div style="padding:16px;font:14px system-ui">' +
        '<p style="color:#b45309;font-weight:700">' + msg + '</p>' +
        '<ul>' + (DATA.sites || []).map(function (s) {
          return '<li>' + String(s.name || '') + '</li>';
        }).join('') + '</ul></div>';
    }
    if (window.AtarRuntime) {
      try { window.AtarRuntime.mount(el, DATA, {}); }
      catch (e) { fallback('Collection error: ' + e.message); }
    } else {
      fallback('Collection runtime unavailable (jsDelivr blocked) — ' + (DATA.sites || []).length + ' sites.');
    }
  })();
  </script>
</body>
</html>
\`\`\`

The shell's fallback function is the only render code left in the specification. Full field shapes + aliases: \`data-contract.md\` (\`type: 'collection'\`).

`;

const GEMINI_CA_HE_DIRECTIVE = `### Rendering Directive (Gemini UI Compatibility)
When the user's language is Hebrew, render ALL structural elements using the maps below while adapting to Gemini's chat interface. Prose remains natural Hebrew. Every visible heading, status line, list item, label, tab name, offer, and closing question must be Hebrew and begin with Hebrew. Do not mix English structural labels into Hebrew output. Technical identifiers may remain English only in code/schema or in parentheses after the Hebrew display name.
- **HTML artifacts (Dashboard, Timeline, KG):** add \`dir="rtl" lang="he"\` to the root element and \`body { direction: rtl; text-align: right; }\` to CSS.
- **No Markdown bullets in Hebrew chat (critical):** Gemini's LTR chat + BiDi push Markdown list markers (\`-\`, \`*\`, \`+\`, \`o\`) and indented sub-lists to the LEFT. In Hebrew chat output, NEVER use Markdown list syntax — simulate lists with a literal \`• \` at the very start of an un-indented line, single level only, no nesting (\`• **[מילה]:** [טקסט]\`). Express hierarchy with bold headings, not indentation.
- **Tables in Hebrew chat (critical RTL layout):** DO NOT use the U+200F (RLM) marker. Gemini renders Hebrew tables right-to-left, so the **FIRST** column in Markdown appears on the far RIGHT (where Hebrew reading starts). Write columns in natural logical order (do NOT reverse column order) using the exact orders in **Table Header Maps** below. Keep Hebrew table cells concise (≤6–8 words) to avoid clipping.
- **Sub-section numbering:** Use simple numbers (1, 2, 3) not decimals (1.0, 2.0, 3.0) in Hebrew output. Write "1 תיאור האתר" not "1.0 תיאור האתר".
- Do not translate methodology concepts that are used as-is in Hebrew professional discourse: CBSA, Context Effect (אפקט-הקשר), Human-in-the-Loop, CSR, DQR.
- Fixed Hebrew display names: מפרט, קריאת הערכה, קריאת אוסף, גרף ידע, דשבורד, נארה גריד, דוח, מצב כתיבה.`;

const GEMINI_CONTINUITY_PREFLIGHT = `### Heavy-turn pre-flight (session continuity)

Before generating the two heaviest interactive Canvas artifacts — the **Dashboard** and the **Knowledge Graph** — pause and offer, in ONE line, then wait:

> "⚡ This is a heavy step (a large interactive Canvas artifact). Would you like to save a 🧷 Resume Capsule first, or go ahead and generate it now?"

- Do not claim access to the user's remaining usage quota.
- **Skip** this offer in Test Mode (autonomous run) or when the user already said "just generate it".

---
`;

const GEMINI_DB_F_RENDERING = `### Rendering — via the \`atar-runtime\` shell (Gemini Canvas)

Both dashboards ([CA-DB] single-assessment, [CA-DB-C] collection) render through the shared **\`atar-runtime\`** package (vanilla JS + D3 / Leaflet, loaded from \`cdn.jsdelivr.net/npm/\`). You emit a thin vanilla-HTML Canvas **shell** that calls \`mount(container, DATA, {})\`. The runtime owns: all tabs + layout, the map (Leaflet + OSM tiles with a zero-network SVG vector fallback), cross-tab entity highlighting, charts/matrices, RTL auto-detection, and the **AI Query** copy-to-chat tab.

> **Mandatory & exclusive (non-negotiable) — KG and both dashboards.** The ONLY permitted artifact is this shell: it loads the pinned \`atar-runtime@0.3.8\` script and calls \`mount(container, DATA, {})\`; you replace **only** \`DATA\`. NEVER write your own *rendering engine* — no d3, \`<svg>\` map, Leaflet, recharts, force layout, hand-built dashboard, or chart/tab renderer — not partially, not "as a fallback," not "to guarantee a render." (Populating \`DATA\` is always fine, **including** a \`custom\` tab's \`html\` content — what is banned is authoring the renderer, not the data it shows.) If the runtime fails to load, **emit the shell anyway** and let its built-in fallback branch render: a failed load is a **finding to report, not something to engineer around**. Self-check before emitting: the artifact must be only the shell + \`DATA\` + the untouched fallback branch; if any d3 / \`<svg\` / Leaflet / chart / force code appears outside that branch, regenerate as the shell.

- **host**: pass \`{}\` (enables the runtime's copy-to-chat AI Query tab cleanly inside Gemini Canvas without external API calls).
- **DATA**: carries a \`type\` (\`assessment\` | \`collection\`) plus a faithful projection of approved upstream fields. See each spec's §2/§3 and \`data-contract.md\` for shapes + supported key aliases. The contract implements the open-vocabulary and projection-fidelity rules in this specification.
- **Sandbox safety**: wrap all script logic in an IIFE \`(function(){ /* all code */ })();\`, avoid browser-global variable names (\`top\`, \`name\`, \`length\`, \`parent\`, \`status\`, \`event\`, \`location\`), guard \`navigator.clipboard.*\` and \`history.pushState/replaceState\` in \`try { … } catch (e) {}\`, and use no browser storage or \`AbortController\`.
- **Dynamic \`tabs[]\`** (types \`table\`/\`cards\`/\`matrix\`/\`prose\`/\`custom\`) carry MA-RA / MA-RC reading results, and — for the single assessment — the Report (always), Debrief, and Session-Analysis tabs as \`prose\`. They render after the fixed tabs, before AI Query.
- **LIM**: no top-of-tab guide banners; the content speaks for itself.

---
`;

export function transformModule(id, raw) {
  let text = raw.replace(/\r\n/g, '\n');

  if (id === '00-core-system') {
    text = replace(
      text,
      /\*\*React artifacts\*\*/,
      '**interactive HTML Canvas artifacts**',
      '00-core-system React artifacts'
    );
    text = replace(
      text,
      /\*\*Artifact JS safety \(all artifacts\)\*\*:[^\n]+/,
      '**Artifact JS safety (all artifacts)**: Keep every artifact\'s custom JavaScript out of the global scope — wrap vanilla-JS in an IIFE `(function(){ /* all code */ })();` — never declare top-level variables with reserved browser-global names (`top`, `name`, `length`, `parent`, `status`, `event`, `location`), and wrap `navigator.clipboard.*` and `history.pushState/replaceState` in `try { … } catch (e) {}` so the Canvas sandbox never throws.',
      '00-core-system JS safety'
    );
  }

  if (id === '01-spec-command') {
    text = replace(
      text,
      /Create it as an editable Markdown document artifact\. After the user edits it, offer to download the artifact's current version\./,
      'Create it as an editable Canvas document (not as code). After the user edits it, offer to export or download the updated Markdown.',
      '01-spec-command canvas document'
    );
  }

  if (id === '30-continuity') {
    text = replace(
      text,
      /### Heavy-turn pre-flight \(budget awareness\)[\s\S]*$/,
      GEMINI_CONTINUITY_PREFLIGHT,
      '30-continuity preflight'
    );
  }

  if (id === '31-ca-he') {
    text = replace(
      text,
      /### Rendering Directive[\s\S]*?(?=\n### Stage Title Map)/,
      GEMINI_CA_HE_DIRECTIVE,
      '31-ca-he directive'
    );
  }

  if (id === '41-ca-kg') {
    text = replace(
      text,
      /> \*\*Platform note \(Claude — externalized runtime\)\*\*:[^\n]+/,
      '> **Platform note (Gemini — externalized runtime)**: The KG renders via the shared **`atar-runtime`** package (vanilla D3, loaded from jsDelivr) inside a Gemini Canvas HTML artifact — **not** inline component code. You emit a thin vanilla-HTML **shell** (§4) that loads the runtime and passes a `DATA` object with `host = {}`; the runtime owns all force layout, sidebar tabs, epistemic display, legend, search/filter, zoom/drag, RTL, and the copy-to-chat AI Query tab. Do **not** generate d3/SVG/force code yourself.',
      '41-ca-kg platform note'
    );
    text = replace(
      text,
      /- The artifact is the \*\*shell in §4\*\*[^\n]+/,
      '- The artifact is the **vanilla-HTML shell in §4** (loads `atar-runtime@0.3.8`, passes `DATA` + `host = {}`). The AI Query tab uses copy-to-chat, handled by the runtime.',
      '41-ca-kg trigger shell note'
    );
    text = replace(
      text,
      /### 4\. Artifact — `atar-runtime` shell[\s\S]*?(?=### 5\. Final Checklist)/,
      KG_HTML_SHELL,
      '41-ca-kg shell'
    );
  }

  if (id === '42-ca-db-f') {
    text = replace(
      text,
      /### Rendering — via the `atar-runtime` shell[\s\S]*$/,
      GEMINI_DB_F_RENDERING,
      '42-ca-db-f rendering'
    );
  }

  if (id === '43-ca-db') {
    text = replace(
      text,
      /- \*\*Format\*\*: the \*\*`atar-runtime` shell\*\* \(§4\) — a thin React artifact[^\n]+/,
      '- **Format**: the **`atar-runtime` shell** (§4) — a thin vanilla-HTML Canvas artifact that loads the runtime and passes `DATA` (`type: \'assessment\'`); the runtime renders all tabs + the map. Per [CA-DB-F]. Do not write inline chart/map/tab code.',
      '43-ca-db format'
    );
    text = replace(
      text,
      /### 4\. Artifact — `atar-runtime` shell[\s\S]*?(?=### 5\. Tabs the runtime renders)/,
      DASHBOARD_HTML_SHELL,
      '43-ca-db shell'
    );
    text = replace(
      text,
      /a live \*\*AI Query\*\* tab \(runtime-owned: `window\.claude\.complete` \+ copy-to-chat fallback\)/,
      'the runtime-owned **AI Query** copy-to-chat tab',
      '43-ca-db ai query'
    );
  }

  if (id === '52-ma-rc') {
    text = replace(
      text,
      /\*\*What it is\*\*: use Claude's \*\*code-execution \(Analysis\) tool\*\*[^\n]+/,
      '**What it is**: when Gemini\'s Python/code-execution environment is available, parse the uploaded tabular file (`pandas`/`csv`), compute exact figures, and — on request — export CSV, structured JSON, or Excel (`.xlsx`). This replaces by-eye reading of distributions with verified counts. If code execution is unavailable in the current session, state plainly that figures were not computed and do not present estimates as verified counts.',
      '52-ma-rc code execution'
    );
    text = text.replace(
      /via SheetJS, or a structured \*\*JSON\*\* dataset\./,
      'or CSV, or a structured **JSON** dataset.'
    );
  }

  if (id === '53-ca-db-c') {
    text = replace(
      text,
      /- \*\*Format\*\*: the \*\*`atar-runtime` shell\*\* \(§3\) — a thin React artifact[^\n]+/,
      '- **Format**: the **`atar-runtime` shell** (§3) — a thin vanilla-HTML Canvas artifact that loads the runtime and passes `DATA` (`type: \'collection\'`); the runtime renders all tabs + the map. Per [CA-DB-F]. Do not write inline chart/map/tab code.',
      '53-ca-db-c format'
    );
    text = replace(
      text,
      /### 3\. Artifact — `atar-runtime` shell[\s\S]*?(?=### 4\. Tabs the runtime renders)/,
      COLLECTION_HTML_SHELL,
      '53-ca-db-c shell'
    );
    text = replace(
      text,
      /a live \*\*AI Query\*\* tab \(runtime-owned\)/,
      'the runtime-owned **AI Query** copy-to-chat tab',
      '53-ca-db-c ai query'
    );
  }

  if (id === '99-end-marker') {
    text = '\n**END OF MASTER PROMPT (Gemini Edition — v11.6)**\n';
  }

  const leak = text.match(/window\.claude|claude\.ai|\bSonnet\b|GPT\/Gemini cannot|Claude Version/);
  if (leak) {
    throw new Error(`Unadapted Claude reference "${leak[0]}" in Gemini module ${id}`);
  }

  return text;
}

export function transformDataContract(raw) {
  let text = raw.replace(/\r\n/g, '\n');
  text = text.replace(
    /^\*\*0\.3\.8 is[^\n]+/m,
    '**0.3.8 is the pinned runtime release for InSites Gemini v11.6.**'
  );
  text = text.replace(
    /## host[\s\S]*$/,
    '## host (Gemini Canvas)\n\nPass `host = {}` when calling `window.AtarRuntime.mount(el, DATA, {})`. The runtime automatically renders the **AI Query** tab in copy-to-chat mode with no API key required.\n'
  );
  return text;
}

export function transformClaimExtractor(raw) {
  let text = raw.replace(/\r\n/g, '\n');
  // Strip YAML frontmatter since this lives inside references/claim-extractor.md
  text = text.replace(/^---\n[\s\S]*?\n---\n+/, '');
  text = text.replace(
    /Extraction agent: Claude Code claim-extractor v1\.1/g,
    'Extraction protocol: InSites claim-extractor codebook v1.1'
  );
  return text;
}
