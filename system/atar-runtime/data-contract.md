# atar-runtime — data contract

**0.3.8 is the current release.** The Claude v11.5, Gemini v11.4 and GPT v11.4 specifications pin it. The DeepSeek V2 specification still pins 0.3.7 until its adapter is removed.

The bot emits a single `DATA` object with a `type` discriminator. `mount(container, DATA, host)` renders it. Canonical field names = the Claude mono spec; `normalize()` also accepts the GPT abbreviated keys (back-compat), so either shape works.

```
type: 'kg' | 'assessment' | 'collection'
```

If `type` is omitted, it is inferred (`nodes`+`edges`→kg, `sites`→collection, else assessment). Optional analytical fields render empty. Malformed required IDs, duplicate IDs, dangling graph edges and invalid tab definitions produce a readable error inside the view; `mount` returns `{ok:false,error}` for synchronous failures. Graph IDs must be nonempty strings; site/context/value IDs must be unique within their arrays; dynamic-tab IDs cannot collide with fixed tabs. Empty graphs are rejected.

Successful dispatch returns `{ok:true,type,live,ready}`. Await `ready` for `{ok:true}` or `{ok:false,error}` after asynchronous rendering; initial `ok` alone is not evidence of a complete graph. The in-view notice changes from loading to ready/error (English/Chinese, or Hebrew for RTL content). Static graph fallback is retained for inspection but reported as an interactive-rendering error. The HTML shell remains responsible for failure to download the runtime itself.

Projection rules in 0.3.8: original inputs are not mutated. Missing/unlabeled KG status stays unclassified, separate from inference counts. Collection `u`, null and omitted statuses mean unknown, never absent (`a` is explicit absence). Missing/non-numeric timeline years appear in a separate Undated events list; numeric zero and negative years remain valid. Missing change type stays neutral. Missing/nonstandard integrity ratings retain exact text and neutral styling. Approved mapping aliases (`mappedValueType`, `mappedCategory`, `mappedTypeCategory`, `mappedPeriodCategory`, `mappedClaimScope`) affect display only; `value_label` is retained in node metadata. Custom HTML tabs remain supported by the runtime; the current DeepSeek shell deliberately accepts only structured tabs.

---

## type: 'kg' (Knowledge Graph) — implemented in 0.1.0

```jsonc
{
  "type": "kg",
  "title": "string",                 // graph title
  "nodes": [
    {
      "id": "string",                 // unique
      "name": "string",               // display label
      "type": "string",               // [CA-EC] canonical English token (e.g. 'Asset', 'Place', 'Cultural Value')
      "meaning": "string",            // 5–12 words, the entity's heritage role
      "value_type": "string",         // optional — a [CA-V] value label
      "epistemic": "sourced | inferred | interpretive | unlabeled", // missing -> unlabeled
      "epistemic_note": "string",     // ≤15 words, shown when epistemic != sourced
      "meta": { "key": "value" }      // optional extra fields shown in the Info tab
    }
  ],
  "edges": [
    { "source": "id", "target": "id", "label": "relationship_verb" }
  ]
}
```

- **Edge keys:** canonical `source`/`target`; the runtime also accepts vis-network's `from`/`to`.
- **Entity `type`:** use the 15 canonical English tokens (auto-translated to Hebrew display labels when the graph is Hebrew). Unknown types get a dynamic colour.
- **Sizing (automatic):** Asset → 16, Cultural Value / has `value_type` → 11, others → 9.
- **Epistemic** markers (💭 interpretive / 〰️ inferred) appear in the Info tab + an Analytics "entities to review" list — never on the node glyph.
- **Budget:** target 10–15 nodes (≤20), ≤25 edges, orphan-free.

### KG back-compat aliases
| canonical | also accepted |
|-----------|---------------|
| `edges[].source` / `edges[].target` | `from` / `to` |
| `title` | `name` |

---

## type: 'assessment' (single-site Assessment Dashboard) — implemented in 0.2.0

8 fixed tabs (Overview · Map · Timeline · Contexts&Values · [Themes] · Integrity · Comparative · Significance) + any `tabs[]` dynamic tabs + a live **AI Query** tab (always last). Themes hides when fewer than 2 themes total.

```jsonc
{
  "type": "assessment",
  "asset": { "name": "string", "location": "string", "type": "string", "period": "string",
             "description": "string", "coordinates": { "lat": 0, "lng": 0 }, "coordinateSource": "string" },
  "coordinates": { "lat": 0, "lng": 0 },          // map marker; falls back to asset.coordinates
  "dataQuality": { "sources": ["string"], "gaps": ["string"] },
  "timeline":  [ { "year": "1923", "yearStart": 1923, "label": "string", "changeType": "structure|use|setting|infrastructure" } ],
  "contexts":  [ { "id": "string", "type": "historical|spatial|social|political|economic|technological|environmental|cultural|religious", "label": "string", "timespan": "string", "relatedValues": ["string"] } ],
  "values":    [ { "id": "string", "name": "string", "category": "string", "evidence": "sourced|inferred|uncertain", "summary": "string" } ],
  "attrTable": [ { "attribute": "string", "values": ["string"], "significance": "string", "implication": "string" } ],
  "authenticity": { "summary": "string", "grid": [ { "aspect": "string", "description": "string", "valueExpression": "string", "rating": "high|medium|low|low-medium" } ] },
  "vulnerability": [ { "value": "string", "form": 0, "material": 0, "use": 0, "setting": 0 } ],   // 0–3 each
  "comparative": { "summary": "string", "sites": [ { "name": "string", "period": "string", "architect": "string", "distinction": "string",
                    "criteria": { "rarity": "high|moderate|low|unknown", "documentation": "...", "condition": "..." }, "coordinates": { "lat": 0, "lng": 0 } } ] },
  "significance": "string",                        // or { "statement": "string" }
  "themes": { "valueThemes": [...], "contextThemes": [...], "threatThemes": [...] },
  "processQuality": { "quickBoosts": ["string"], "nextSteps": ["string"] },
  "tabs": [ { "id": "string", "label": "string", "icon": "📄", "type": "table|cards|matrix|prose|custom", "data": {} } ]
}
```

## type: 'collection' (multi-site Collection Dashboard) — implemented in 0.2.0

4 fixed tabs (Overview · Map · Values · [Themes]) + `tabs[]` dynamic + live **AI Query** (last). Map markers are depth-coloured (rich/medium/thin) with a depth filter; clicking a site name anywhere zooms its marker.

```jsonc
{
  "type": "collection",
  "collection": { "name": "string", "source": "string", "depth": "string", "date": "string", "itemCount": 0 },
  "sites": [ {
    "id": "string", "name": "string", "region": "string", "lat": 0, "lng": 0,
    "depth": "rich|medium|thin", "type": "string", "typeCategory": "string", "period": "string", "periodCategory": "string",
    "description": "string", "significanceSummary": "string", "highlight": "string",
    "values": { "Historical": "e|i|a|u", "Scientific": "e|i|a|u" }, // e=explicit, i=implied, a=explicit absence, u=unknown; omitted/null -> unknown
    "valueSpecs": { "Historical": "string" }, "integrity": "string", "integrityNote": "string",
    "threats": ["string"], "comparativeBasis": "string", "claimScope": "local|regional|national|international"
  } ],
  "themes": [ { "id": "string", "label": "string", "description": "string", "sites": ["siteId"], "evidence": { "siteId": "string" } } ],
  "collectionSummary": { "narrative": "string", "patterns": ["string"], "gaps": ["string"], "distinctives": ["string"] },
  "tabs": [ { "id": "string", "label": "string", "icon": "📄", "type": "table|cards|matrix|prose|custom", "data": {} } ]
}
```

### Assessment / Collection back-compat aliases (GPT abbreviated ↔ Claude full)
`normalize()` accepts BOTH key sets, so either shape works:

| canonical (Claude) | also accepted (GPT) |
|--------------------|---------------------|
| `timeline[].yearStart` / `.changeType` | `ys` / `ct` |
| `contexts[].relatedValues` / `.timespan` | `rv` / `ts` |
| `values[].category` / `.evidence` | `cat` / `ev` |
| `attrTable[]` `.attribute/.values/.significance/.implication` | `attr/vals/sig/impl` · `attributeTable` |
| `authenticity.grid` / `.summary` | `nara` / `naraSummary` |
| `authenticity.grid[].description` / `.valueExpression` | `desc` / `ve` |
| `comparative.sites` / `…[].criteria` / `.architect` / `.distinction` | `comparators` / `crit` / `arch` / `dist` |
| `vulnerability` | `vuln` |
| `processQuality.quickBoosts` / `.nextSteps` | `pq.boosts` / `pq.next` |
| `significance` (string) | `significance.statement` (object) |

- **Map:** Leaflet loads from cdnjs (no iframe), OSM tiles; on Leaflet/tile failure a zero-network SVG vector map renders instead. Sites/comparators with `lat`/`lng` = `null` are skipped; if none have coordinates the Map tab shows a placeholder. Where the page refuses images from other origins, a local tile pack passed as `host.mapTiles` keeps the Leaflet map (see **host**; unreleased).
- **Dynamic tabs (`tabs[]`):** `type` = `table` (`{columns, rows}`) · `cards` (`{cards:[{title,subtitle,body,level,badges}]}`) · `matrix` (`{rowLabels,colLabels,cells}`) · `prose` (`{sections:[{title,body}]}`, `**bold**` supported) · `custom` (`{html}`). Cells matching an asset/site name auto-link to its tab/marker. Dynamic tabs render after the fixed tabs, before AI Query, in array order.
- **Assessment Report / Debrief / Session-Analysis convention** (single-assessment only): these are NOT fixed tabs — emit them as dynamic `tabs[]` of `type:'prose'`, in this order, with these ids/icons so the mono and runtime agree:
  - `{ id:'report', label:'Report', icon:'📄', type:'prose', data:{ sections:[…] } }` — **always**; sections: Assessment Overview · Key Values · Integrity Snapshot · Significance Statement · Process & Methodology · (≤2 of: Context Effects / Priority Insights / Comparative Position) · optional Session Analytics / User Reflections · a final "📥 Ask in chat to export…" note.
  - `{ id:'debrief', label:'Debrief', icon:'💬', type:'prose' }` — only if the post-Stage-6 Debrief was completed (3 question/response sections).
  - `{ id:'session', label:'Session Analysis', icon:'📊', type:'prose' }` — only if opted in (Interaction Map · Self-Reflection · Session Signature).

---

## host

```
host = { complete?: (prompt: string) => Promise<string>, mapTiles?: TilePack }
```

On Claude the shell passes `window.claude.complete` → the AI-Query tab runs live. With no `complete`, it falls back to copy-to-chat. The runtime never calls `AbortController` (DataCloneError); timeouts use `Promise.race`.

### host.mapTiles — a local tile pack (unreleased: in the source, not in 0.3.8)

A page that refuses images from other origins (a Claude artifact does) cannot load live map tiles, and the map falls back to the schematic one. A tile pack is a small set of raster tiles that travels with the page, so the Leaflet map stays. It is part of `host` and not of `DATA`: it is presentation material, and `DATA` stays a projection of the approved findings.

```jsonc
host.mapTiles = {
  // one of the two:
  "urlTemplate": "tiles/{z}/{x}/{y}.png",              // files published beside the page (a relative URL)
  "tiles": { "12/2452/1647": "data:image/png;base64,…" }, // images embedded in the page, keyed z/x/y
  "minZoom": 9, "maxZoom": 15,                         // the zoom levels the pack holds; read from the keys of `tiles` when omitted, required with `urlTemplate`
  "bounds": [[32.8, 35.2], [33.5, 36.0]],              // [[south, west], [north, east]]: how far the map may pan
  "attribution": [ { "text": "© OpenStreetMap contributors", "url": "https://www.openstreetmap.org/copyright" } ]
                                                       // required: a string, or a list of strings and { text, url } links
}
```

- With a pack, zoom stays within `minZoom`–`maxZoom` (the fitted view, a single point's view and the zoom on a clicked site are clamped to it), panning stays within `bounds`, and the attribution is always shown on the map. No request leaves the page's origin for a tile.
- `bounds` limits panning only. A pack usually holds, at its lower zooms, tiles that reach past `bounds`; they are drawn. Above the zoom at which all points fit, a pack usually covers one map panel around each point, and the map is blank beyond that.
- A point outside `bounds` (a comparator in another country, say) keeps its marker but is out of reach on the map; the first view is fitted to the points inside. Always give `bounds`: without it the first view is fitted to every point, and where that view holds no tile of the pack the schematic map is shown.
- The lowest zoom of the pack should be no higher than the zoom at which the points inside `bounds` fit one map panel.
- A pack with no tiles, no attribution or no point inside its `bounds` is ignored, and the map behaves as it does without one: live tiles on an ordinarily served page, the schematic map where they are refused.
- A pack whose tiles do not load (the files are missing, or the page refuses them) gives the schematic map after the tile timeout, as failed live tiles do.
- The tiles must come from a source whose terms allow fetching them in advance and passing them on with a page. The OpenStreetMap tile servers do not allow it. The attribution the source requires goes in `attribution`.
