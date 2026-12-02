#!/usr/bin/env python3
"""InSites session export — v0.1.

Copies an InSites assessment conversation out of the saved session file,
mechanically, without the model retyping anything. Produces:
  <name>-transcript.md   the whole conversation, verbatim (text turns)
  <name>-record.json     final version of every stage section + KG / dashboard DATA
  <name>-record.html     the same stages, readable, printable to PDF

Usage:
  python3 -I insites_export.py [--session PATH] [--name NAME] [--out DIR]

Nothing here interprets the assessment. Every text field is copied from the
session file; anything the script cannot copy faithfully is listed in
"warnings" in the JSON and in the run output.
"""
import argparse, datetime, glob, hashlib, html, json, os, re, subprocess, sys

SCHEMA = "insites-record/0.1"
STAGE_HEAD = re.compile(r"^(#{2,3})[ \t]*([0-6])\.(\d+)\b[^\n]*$", re.M)
STATUS_SEP = re.compile(r"^\s*─{3,}\s*$", re.M)
STATUS_LINE = re.compile(r"([0-6])️?⃣\s*(?:Stage|שלב)\s*([0-6])/6", re.I)
STRIP_TAGS = [
    re.compile(r"<system-reminder>.*?</system-reminder>", re.S),
    re.compile(r"<(local-command-[a-z]+|command-[a-z]+)>.*?</\1>", re.S),
]
HEB = re.compile(r"[֐-׿]")
LAT = re.compile(r"[A-Za-z]")


# ---------------------------------------------------------------- session file
def find_session(explicit):
    if explicit:
        return explicit
    files = [f for f in glob.glob(os.path.expanduser("~/.claude/projects/*/*.jsonl"))]
    if not files:
        sys.exit("ERROR: no saved session file found under ~/.claude/projects/. "
                 "This conversation has no workspace session file; mechanical export is not possible here.")
    return max(files, key=os.path.getmtime)


def load(path):
    rows, bad = [], 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                rows.append(json.loads(line))
            except Exception:
                bad += 1
    return rows, bad


def clean(text):
    for rx in STRIP_TAGS:
        text = rx.sub("", text)
    return text.strip()


# ---------------------------------------------------------------- turns + file replay
def walk(rows, warnings):
    """Return (turns, data_events). Turns = [{role, text, tools, ts}]."""
    turns, files, data_events, title = [], {}, [], None
    compact = 0
    for o in rows:
        t = o.get("type")
        if t == "ai-title" and o.get("aiTitle"):
            title = o["aiTitle"]
        if t not in ("user", "assistant") or o.get("isSidechain") or o.get("isMeta"):
            continue
        if o.get("isCompactSummary"):
            compact += 1
            continue
        msg = o.get("message") or {}
        cont = msg.get("content")
        blocks = [{"type": "text", "text": cont}] if isinstance(cont, str) else (cont or [])
        texts, tools = [], []
        for b in blocks:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "text":
                texts.append(b.get("text", ""))
            elif b.get("type") == "tool_use" and t == "assistant":
                tools.append(b.get("name", "?"))
                replay(b, files, data_events, len(turns), warnings)
        text = clean("\n".join(texts))
        if not text and not tools:
            continue
        if turns and turns[-1]["role"] == t:
            if text:
                turns[-1]["text"] = (turns[-1]["text"] + "\n\n" + text).strip()
            turns[-1]["tools"] += tools
        elif text:
            turns.append({"role": t, "text": text, "tools": tools, "ts": o.get("timestamp")})
        elif turns:
            turns[-1]["tools"] += tools
    if compact:
        warnings.append(f"{compact} compaction summary message(s) skipped; original turns before them are kept in the file and exported.")
    return turns, data_events, title


def replay(block, files, data_events, turn_idx, warnings):
    """Rebuild written files from Write / Edit / Artifact-edits, and scan for DATA."""
    name, inp = block.get("name"), block.get("input") or {}
    path = inp.get("file_path")
    if name == "Write" and path:
        files[path] = inp.get("content", "")
    elif name == "Edit" and path:
        if path not in files:
            warnings.append(f"Edit of {os.path.basename(path)} without a recorded Write; edit not replayed.")
            return
        old, new = inp.get("old_string", ""), inp.get("new_string", "")
        if old not in files[path]:
            warnings.append(f"Edit of {os.path.basename(path)} could not be replayed (old text not found).")
            return
        files[path] = files[path].replace(old, new) if inp.get("replace_all") else files[path].replace(old, new, 1)
    elif name == "Artifact" and path and inp.get("edits"):
        if path not in files:
            warnings.append(f"Artifact edits on {os.path.basename(path)} without a recorded Write; not replayed.")
            return
        for e in inp["edits"]:
            if e.get("old_str", "") in files[path]:
                files[path] = files[path].replace(e["old_str"], e.get("new_str", ""), 1)
            else:
                warnings.append(f"Artifact edit on {os.path.basename(path)} could not be replayed.")
    elif name == "Bash" and "DATA" in (inp.get("command") or ""):
        scan_data(inp["command"], "bash command", data_events, turn_idx, warnings)
        return
    else:
        return
    if path and "DATA" in files.get(path, ""):
        scan_data(files[path], os.path.basename(path), data_events, turn_idx, warnings)


def extract_object(src, start):
    """Balanced-brace slice from src[start] == '{', respecting strings and comments."""
    depth, i, q = 0, start, None
    while i < len(src):
        c = src[i]
        if q:
            if c == "\\":
                i += 2
                continue
            if c == q:
                q = None
        elif c in "'\"`":
            q = c
        elif src.startswith("//", i):
            i = src.find("\n", i)
            if i < 0:
                return None
            continue
        elif src.startswith("/*", i):
            i = src.find("*/", i) + 2
            continue
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return src[start:i + 1]
        i += 1
    return None


def to_json(literal):
    try:
        return json.loads(literal)
    except Exception:
        pass
    js = ("const vm=require('vm');const s=require('fs').readFileSync(0,'utf8');"
          "process.stdout.write(JSON.stringify(new vm.Script('('+s+')').runInNewContext({},{timeout:2000})));")
    try:
        r = subprocess.run(["node", "-e", js], input=literal, capture_output=True, text=True, timeout=10)
        if r.returncode == 0:
            return json.loads(r.stdout)
    except Exception:
        pass
    return None


def scan_data(src, origin, data_events, turn_idx, warnings):
    for m in re.finditer(r"\bDATA\s*=\s*\{", src):
        lit = extract_object(src, m.end() - 1)
        if not lit:
            continue
        obj = to_json(lit)
        if obj is None:
            warnings.append(f"DATA object in {origin} (turn {turn_idx}) could not be parsed; not exported.")
            continue
        kind = obj.get("type") if isinstance(obj, dict) else None
        if kind in ("kg", "assessment", "collection"):
            data_events.append({"type": kind, "turn": turn_idx, "origin": origin, "data": obj})


# ---------------------------------------------------------------- stages
def stage_sections(turns):
    """Every '## N.x' section in assistant turns, in order. Section ends at the next
    stage heading or the status separator."""
    out = []
    for idx, t in enumerate(turns):
        if t["role"] != "assistant":
            continue
        text = t["text"]
        heads = list(STAGE_HEAD.finditer(text))
        for k, h in enumerate(heads):
            end = heads[k + 1].start() if k + 1 < len(heads) else len(text)
            sep = STATUS_SEP.search(text, h.end(), end)
            if sep:
                end = sep.start()
            out.append({
                "stage": int(h.group(2)), "id": f"{h.group(2)}.{h.group(3)}",
                "heading": h.group(0).lstrip("#").strip(),
                "text": text[h.start():end].rstrip(), "turn": idx,
            })
    return out


def final_stages(sections, warnings):
    latest, versions = {}, {}
    for s in sections:
        versions.setdefault(s["id"], []).append(s["turn"])
        latest[s["id"]] = s
    stages = {}
    for sid in sorted(latest, key=lambda x: tuple(int(p) for p in x.split("."))):
        s = latest[sid]
        stages.setdefault(str(s["stage"]), []).append({
            "id": sid, "heading": s["heading"], "text": s["text"],
            "final_turn": s["turn"], "version_turns": versions[sid],
        })
    missing = [str(n) for n in range(7) if str(n) not in stages]
    if missing:
        warnings.append("No section heading found for stage(s): " + ", ".join(missing) + ".")
    for sid, v in versions.items():
        if len(v) > 1:
            warnings.append(f"Section {sid} appears {len(v)} times (turns {v}); the last one is exported. Check it is the approved one.")
    return stages


def late_change_hints(turns, sections):
    """Assistant turns that end on a later stage's status line but talk about an earlier
    stage without reprinting it. Heuristic: reported for human check, never acted on."""
    printed = {}
    for s in sections:
        printed.setdefault(s["turn"], set()).add(s["stage"])
    hints = []
    for idx, t in enumerate(turns):
        if t["role"] != "assistant":
            continue
        st = STATUS_LINE.search(t["text"])
        if not st:
            continue
        cur = int(st.group(2))
        for n in range(cur):
            if re.search(rf"(Stage|שלב)\s*{n}\b", t["text"]) and n not in printed.get(idx, set()) \
               and re.search(r"(moved|changed|updated|revised|replaced|removed|added|שיניתי|עדכנתי|העברתי|הוספתי|הסרתי|תיקנתי)", t["text"], re.I):
                hints.append({"turn": idx, "stage": n})
    return hints


# ---------------------------------------------------------------- output
def lang_of(text):
    return "he" if len(HEB.findall(text)) > len(LAT.findall(text)) else "en"


def write_transcript(turns, path, meta):
    lines = [f"# {meta['title'] or 'InSites session'} — transcript", "",
             f"Exported {meta['exported_at']} from `{meta['session_file']}` (sha256 {meta['sha256'][:12]}…). "
             "Text turns copied verbatim; tool calls listed by name only.", ""]
    for i, t in enumerate(turns):
        who = "User" if t["role"] == "user" else "Claude"
        lines += [f"## [{i}] {who}" + (f" · {t['ts']}" if t.get("ts") else ""), "", t["text"], ""]
        if t["tools"]:
            lines += [f"*Tools: {', '.join(t['tools'])}*", ""]
    open(path, "w", encoding="utf-8").write("\n".join(lines))


def md_to_html(md):
    try:
        import markdown
        return markdown.markdown(md, extensions=["tables", "fenced_code", "sane_lists"])
    except Exception:
        return "<pre>" + html.escape(md) + "</pre>"


def write_html(record, path):
    lang = record["language"]
    d = "rtl" if lang == "he" else "ltr"
    L = {"he": ("דוח שלבים", "שלב", "הדפס / שמור כ-PDF", "אזהרות ייצוא", "נוסח סופי מתוך השיחה, מועתק כלשונו. גרסאות קודמות של סעיף: תורות"),
         "en": ("Stage record", "Stage", "Print / save as PDF", "Export warnings", "Final text from the conversation, copied verbatim. Earlier versions of a section: turns")}[lang]
    body = []
    for n in sorted(record["stages"], key=int):
        body.append(f'<section><h1 class="stage">{L[1]} {n}</h1>')
        for s in record["stages"][n]:
            note = ""
            if len(s["version_turns"]) > 1:
                note = f'<p class="ver">{L[4]} {", ".join(map(str, s["version_turns"][:-1]))}</p>'
            body.append(md_to_html(s["text"]) + note)
        body.append("</section>")
    warn = ""
    if record["warnings"]:
        warn = f'<aside><h2>{L[3]}</h2><ul>' + "".join(f'<li dir="auto">{html.escape(w)}</li>' for w in record["warnings"]) + "</ul></aside>"
    vis = ", ".join(k for k, v in record["visuals"].items() if v) or "—"
    doc = f"""<!doctype html><html lang="{lang}" dir="{d}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(record['title'] or L[0])}</title>
<style>
body{{font:15px/1.6 "DejaVu Sans",Arial,sans-serif;max-width:860px;margin:0 auto;padding:24px 16px;color:#1f2933;background:#fff}}
header{{border-bottom:2px solid #1f2933;margin-bottom:20px}} h1.stage{{font-size:1.3em;border-bottom:1px solid #ccd;padding-bottom:4px;margin-top:2em}}
table{{border-collapse:collapse;width:100%;margin:.8em 0;font-size:.92em}} th,td{{border:1px solid #bcc;padding:4px 6px;vertical-align:top;text-align:start}}
th{{background:#eef1f4}} .meta{{color:#555;font-size:.85em}} .ver{{color:#8a5a00;font-size:.8em}} aside{{background:#fff7e6;border:1px solid #f0c36d;padding:8px 14px;margin:20px 0}}
button{{padding:6px 12px;cursor:pointer}} pre{{white-space:pre-wrap}}
@media print{{button{{display:none}} section{{break-before:page}} section:first-of-type{{break-before:auto}} body{{max-width:none}}}}
</style></head><body>
<header><h1>{html.escape(record['title'] or L[0])}</h1>
<p class="meta">{L[0]} · {record['exported_at']} · {SCHEMA} · visuals in JSON: {vis}</p>
<button onclick="window.print()">{L[2]}</button></header>
{warn}{''.join(body)}</body></html>"""
    open(path, "w", encoding="utf-8").write(doc)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--session")
    ap.add_argument("--name")
    ap.add_argument("--out", default="insites-export")
    a = ap.parse_args()

    path = find_session(a.session)
    raw = open(path, "rb").read()
    rows, bad = load(path)
    warnings = [f"{bad} unreadable line(s) in the session file."] if bad else []
    turns, data_events, title = walk(rows, warnings)
    sections = stage_sections(turns)
    stages = final_stages(sections, warnings)
    hints = late_change_hints(turns, sections)
    for h in hints:
        warnings.append(f"Turn {h['turn']} may change Stage {h['stage']} without reprinting it; the exported Stage {h['stage']} may not be final.")

    visuals = {}
    for kind in ("assessment", "kg", "collection"):
        ev = [e for e in data_events if e["type"] == kind]
        if ev:
            visuals[{"assessment": "dashboard"}.get(kind, kind)] = {
                "data": ev[-1]["data"], "from_turn": ev[-1]["turn"], "origin": ev[-1]["origin"], "versions": len(ev)}

    stage_text = " ".join(s["text"] for v in stages.values() for s in v)
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    sha = hashlib.sha256(raw).hexdigest()
    first = stages.get("0", [{}])[0].get("heading")
    record = {
        "schema": SCHEMA, "exported_at": now, "session_file": path, "sha256": sha,
        "title": title or first, "stage0_heading": first,
        "language": lang_of(stage_text or " ".join(t["text"] for t in turns)),
        "turn_count": len(turns), "stages_found": sorted(stages, key=int),
        "stages": stages, "visuals": visuals, "warnings": warnings,
    }
    name = a.name or f"insites-{datetime.date.today().isoformat()}-{os.path.basename(path)[:8]}"
    os.makedirs(a.out, exist_ok=True)
    out = {k: os.path.join(a.out, f"{name}-{k}") for k in ("transcript.md", "record.json", "record.html")}
    write_transcript(turns, out["transcript.md"], {"title": record["title"], "exported_at": now, "session_file": path, "sha256": sha})
    json.dump(record, open(out["record.json"], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    write_html(record, out["record.html"])

    print(f"session file : {path} ({len(raw):,} bytes, {len(rows)} records)")
    print(f"turns        : {len(turns)}  (user {sum(t['role']=='user' for t in turns)}, assistant {sum(t['role']=='assistant' for t in turns)})")
    print(f"stages found : {', '.join(record['stages_found']) or 'none'}")
    for n in record["stages_found"]:
        print(f"   stage {n}: " + "; ".join(f"{s['id']} (turn {s['final_turn']}, {len(s['version_turns'])} version{'s' if len(s['version_turns'])>1 else ''})" for s in stages[n]))
    print(f"visuals      : " + (", ".join(f"{k} from turn {v['from_turn']} ({v['versions']} version(s))" for k, v in visuals.items()) or "none"))
    print("warnings     :" + ("" if warnings else " none"))
    for w in warnings:
        print("   - " + w)
    for k, p in out.items():
        print(f"wrote        : {os.path.abspath(p)}")


if __name__ == "__main__":
    main()
