#!/usr/bin/env python3
"""InSites session export — v0.2.

Copies an InSites assessment conversation out of the saved session file,
mechanically, without the model retyping anything. Produces:
  <name>-transcript.md   the whole conversation, verbatim (text turns)
  <name>-record.json     every stage section with all its printed versions,
                         the knowledge-graph / dashboard DATA, and warnings
  <name>-record.html     the stages as printed, readable, printable to PDF

Usage:
  python3 -I insites_export.py [--session PATH] [--name NAME] [--out DIR]

Nothing here interprets the assessment. Every text field is copied from the
session file. What the script removes is fixed conversational wording that the
specification prescribes (closing questions, the notation key, the Stage 5
menu); what it cannot copy faithfully is reported as a warning. It never
merges a correction into earlier text: a partial reprint is shown after the
text it updates, labelled with its turn.

Python 3 standard library only.
"""
import argparse, datetime, glob, hashlib, html, json, os, re, subprocess, sys

SCHEMA = "insites-record/0.2"
STAGE_HEAD = re.compile(r"^(#{2,3})[ \t]*(?:[^\w\s#][^\w\s]*[ \t]*)?([0-6])\.(\d+)\b[^\n]*$", re.M)
STATUS_SEP = re.compile(r"^\s*─{3,}\s*$", re.M)
STATUS_LINE = re.compile(r"([0-6])️?⃣\s*(?:Stage|שלב)\s*([0-6])/6", re.I)
STRIP_TAGS = [
    re.compile(r"<system-reminder>.*?</system-reminder>", re.S),
    re.compile(r"<(local-command-[a-z]+|command-[a-z]+)>.*?</\1>", re.S),
]
HEB = re.compile(r"[֐-׿]")
LAT = re.compile(r"[A-Za-z]")

# A heading that announces a partial reprint ("changed rows", "replace the closing passage").
PARTIAL = re.compile(r"\b(changed|added|replace[sd]?|unchanged|new rows|rows only|closing passage)\b"
                     r"|ששונו|שונו|שנוספו|נוספו|החלפ|ללא שינוי|בלבד\)", re.I)
# Fixed wording the specification adds around stage content.
LEGEND = re.compile(r"〰️?\s*=.*💭\s*=")
EXPAND_LINE = re.compile(r"^\s*\**\s*(Expand|הרחבה|להרחבה)\s*\**\s*:")
CLOSING = re.compile(r"^\s*\**\s*(Continue to Stage|Continue,|Anything to add|Confirm this version|Expand or update"
                     r"|Shall we|Ready to (continue|move)|להמשיך לשלב|האם להמשיך|לאשר את|מאשר|מאשרת|להוסיף, לתקן|להוסיף או לתקן)", re.I)
CLOSING_ANY = re.compile(r"Continue to Stage \d|להמשיך לשלב \d")
WHATS_NEXT = re.compile(r"What'?s Next|מה הלאה|מה עכשיו", re.I)
# Signs, inside a later turn, that an already printed stage was revised.
REVISED_EN = re.compile(r"(?<![a-z])Revised\b|\bI'?ve (?:also )?(?:changed|moved|removed|added|replaced|updated|corrected|dropped|fixed|withdrawn|merged|folded|reworded)\b"
                        r"|\bI have (?:changed|moved|removed|added|replaced|updated|corrected|dropped|fixed|withdrawn)\b|\bnow reads\b")
REVISED_HE = re.compile(r"(?<!לא )(?:תיקנתי|שיניתי|הסרתי|הוספתי|עדכנתי|החלפתי|משכתי|הורדתי|נוסח מתוקן|בנוסח המתוקן)")
DONE_CHANGE = re.compile(r"\b(?:I'?ve|I have|we'?ve)\b[^.?!]*\b(?:moved|changed|updated|revised|replaced|removed|added|fixed|corrected|withdrawn|dropped)\b"
                         r"|\b(?:now|has been|have been)\s+(?:\w+\s+)?(?:fixed|moved|changed|updated|corrected|replaced|removed|added)\b", re.I)
CONDITIONAL = re.compile(r"\b(if|would|could|should|has to|have to|needs? to|can|may)\b|(?:^|\s)(אם|צריך|אפשר|ייתכן)\s", re.I)
VISUAL_TOOLS = {"Artifact", "Skill", "show_widget"}
DEBRIEF = re.compile(r"\[CA-IP\]|Session Report|Session Debrief|Debrief")

STAGE_NAMES = {
    "en": ["Preliminary Review", "Contexts", "Values", "Authenticity & Integrity",
           "Comparative Analysis", "Cultural Significance Statement", "Quality Check & Summary"],
    "he": ["בדיקת מידע מקדימה", "תיאור והקשרים", "ערכים", "אותנטיות ושלמות",
           "ניתוח השוואתי", "הצהרת משמעות תרבותית", "בקרת איכות וסיכום"],
}
UI = {
    "en": dict(record="Stage record", stage="Stage", print="Print / save as PDF", contents="Contents",
               key="Notation", update="Update", turn="turn", printed="As printed in the conversation.",
               revised="This stage may have been revised later in the conversation, in turn {t}. The text below is as printed; check that turn in the transcript.",
               revised_pl="This stage may have been revised later in the conversation, in turns {t}. The text below is as printed; check those turns in the transcript.",
               prov="Copied verbatim from the session file", exported="Exported", turns="turns",
               more="Earlier versions, warnings and the graph and dashboard data are in the record JSON.",
               missing="Not found in the conversation.", table="Table"),
    "he": dict(record="דוח שלבים", stage="שלב", print="הדפסה / שמירה כ-PDF", contents="תוכן העניינים",
               key="סימון", update="עדכון", turn="תורה", printed="כפי שהודפס בשיחה.",
               revised="ייתכן שהשלב תוקן בהמשך השיחה, בתורה {t}. הנוסח כאן הוא כפי שהודפס; כדאי לבדוק את התורה הזו בתמליל.",
               revised_pl="ייתכן שהשלב תוקן בהמשך השיחה, בתורות {t}. הנוסח כאן הוא כפי שהודפס; כדאי לבדוק את התורות האלה בתמליל.",
               prov="הועתק כלשונו מקובץ השיחה", exported="יוצא", turns="תורות",
               more="גרסאות קודמות, אזהרות ונתוני הגרף והדשבורד נמצאים בקובץ ה-JSON.",
               missing="לא נמצא בשיחה.", table="טבלה"),
}
KEY = {
    "en": [("", "no mark", "stated in the sources"), ("〰️", "〰️", "inferred from two or more pieces of evidence"),
           ("💭", "💭", "interpretation, open to challenge")],
    "he": [("", "ללא סימון", "מפורש במקור"), ("〰️", "〰️", "מוסק משתי ראיות או יותר"), ("💭", "💭", "פרשנות, פתוחה לערעור")],
}


# ---------------------------------------------------------------- session file
def find_session(explicit):
    if explicit:
        return explicit
    files = glob.glob(os.path.expanduser("~/.claude/projects/*/*.jsonl"))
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
    """Return (turns, data, title). Turns = [{role, text, tools, ts}]."""
    turns, title, compact = [], None, 0
    data = {"files": {}, "ok": [], "failed": [], "published": {}}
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
                replay(b, data, len(turns), o.get("cwd"), warnings)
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
    return turns, data, title


def replay(block, data, turn_idx, cwd, warnings):
    """Rebuild written files from Write / Edit / Artifact-edits, note published files, and scan for DATA."""
    files = data["files"]
    name, inp = block.get("name"), block.get("input") or {}
    path = inp.get("file_path")
    if name == "Artifact" and path:
        full = path if os.path.isabs(path) else os.path.join(cwd or "", path)
        data["published"][full] = turn_idx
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
            return
        for e in inp["edits"]:
            if e.get("old_str", "") in files[path]:
                files[path] = files[path].replace(e["old_str"], e.get("new_str", ""), 1)
            else:
                warnings.append(f"Artifact edit on {os.path.basename(path)} could not be replayed.")
    elif name == "Bash" and "DATA" in (inp.get("command") or ""):
        scan_data(inp["command"], "bash command", turn_idx, data, "replay")
        return
    else:
        return
    if path and "DATA" in files.get(path, ""):
        scan_data(files[path], os.path.basename(path), turn_idx, data, "replay")


def read_published(data):
    """The files published as artifacts, as they stand on disk now. A dashboard or
    graph built by a script holds its computed DATA only here."""
    for full, turn in data["published"].items():
        try:
            src = open(full, encoding="utf-8").read()
        except Exception:
            continue
        if "DATA" in src:
            scan_data(src, "published file " + os.path.basename(full), turn, data, "disk")


# ---------------------------------------------------------------- DATA objects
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


class _JS:
    """Reads a JavaScript object literal made only of data (no variables or calls)."""
    ESC = {"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f", "v": "\v", "0": "\0"}

    def __init__(self, s):
        self.s, self.i = s, 0

    def ws(self):
        s = self.s
        while self.i < len(s):
            if s[self.i].isspace():
                self.i += 1
            elif s.startswith("//", self.i):
                j = s.find("\n", self.i)
                self.i = len(s) if j < 0 else j
            elif s.startswith("/*", self.i):
                j = s.find("*/", self.i)
                if j < 0:
                    raise ValueError("comment")
                self.i = j + 2
            else:
                break

    def value(self):
        self.ws()
        c = self.s[self.i]
        if c == "{":
            return self.obj()
        if c == "[":
            return self.arr()
        if c in "'\"`":
            return self.string()
        m = re.compile(r"-?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?").match(self.s, self.i)
        if m:
            self.i = m.end()
            n = m.group(0)
            return float(n) if any(x in n for x in ".eE") else int(n)
        m = re.compile(r"[A-Za-z_$][\w$]*").match(self.s, self.i)
        if m and m.group(0) in ("true", "false", "null", "undefined"):
            self.i = m.end()
            return {"true": True, "false": False}.get(m.group(0))
        raise ValueError(f"not data at {self.i}")

    def string(self):
        q, s, out = self.s[self.i], self.s, []
        self.i += 1
        while True:
            c = s[self.i]
            if c == q:
                self.i += 1
                return "".join(out)
            if q == "`" and s.startswith("${", self.i):
                raise ValueError("template expression")
            if c == "\\":
                n = s[self.i + 1]
                if n == "u":
                    if s[self.i + 2] == "{":
                        j = s.index("}", self.i)
                        out.append(chr(int(s[self.i + 3:j], 16)))
                        self.i = j + 1
                    else:
                        out.append(chr(int(s[self.i + 2:self.i + 6], 16)))
                        self.i += 6
                    continue
                if n == "x":
                    out.append(chr(int(s[self.i + 2:self.i + 4], 16)))
                    self.i += 4
                    continue
                if n == "\n":
                    self.i += 2
                    continue
                out.append(self.ESC.get(n, n))
                self.i += 2
                continue
            out.append(c)
            self.i += 1

    def key(self):
        self.ws()
        c = self.s[self.i]
        if c in "'\"`":
            return self.string()
        m = re.compile(r"[A-Za-z_$À-￿][\w$À-￿]*|\d+").match(self.s, self.i)
        if not m:
            raise ValueError(f"key at {self.i}")
        self.i = m.end()
        return m.group(0)

    def obj(self):
        self.i += 1
        out = {}
        while True:
            self.ws()
            if self.s[self.i] == "}":
                self.i += 1
                return out
            k = self.key()
            self.ws()
            if self.s[self.i] != ":":
                raise ValueError(f"':' at {self.i}")
            self.i += 1
            out[k] = self.value()
            self.ws()
            if self.s[self.i] == ",":
                self.i += 1
            elif self.s[self.i] != "}":
                raise ValueError(f"',' at {self.i}")

    def arr(self):
        self.i += 1
        out = []
        while True:
            self.ws()
            if self.s[self.i] == "]":
                self.i += 1
                return out
            out.append(self.value())
            self.ws()
            if self.s[self.i] == ",":
                self.i += 1
            elif self.s[self.i] != "]":
                raise ValueError(f"',' at {self.i}")


def to_json(literal):
    try:
        return json.loads(literal)
    except Exception:
        pass
    try:
        p = _JS(literal)
        v = p.value()
        p.ws()
        if p.i == len(literal):
            return v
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


def kind_of(obj=None, raw="", origin=""):
    if isinstance(obj, dict) and obj.get("type") in ("kg", "assessment", "collection"):
        return obj["type"]
    m = re.search(r"""\btype\s*:\s*['"`](kg|assessment|collection)['"`]""", raw)
    if m:
        return m.group(1)
    o = origin.lower()
    if "kg" in o or "graph" in o:
        return "kg"
    if "dash" in o:
        return "assessment"
    return None


def scan_data(src, origin, turn_idx, data, source):
    for m in re.finditer(r"\bDATA\s*=\s*\{", src):
        lit = extract_object(src, m.end() - 1)
        if not lit:
            continue
        obj = to_json(lit)
        kind = kind_of(obj, lit, origin)
        ev = {"kind": kind, "turn": turn_idx, "origin": origin, "source": source}
        if obj is None:
            data["failed"].append(dict(ev, raw=lit))
        elif kind:
            data["ok"].append(dict(ev, data=obj))


def pick_visuals(data, warnings):
    visuals = {}
    label = {"assessment": "dashboard", "kg": "kg", "collection": "collection"}
    for kind in ("assessment", "kg", "collection"):
        ok = sorted((e for e in data["ok"] if e["kind"] == kind), key=lambda e: (e["turn"], e["source"] == "disk"))
        bad = [e for e in data["failed"] if e["kind"] == kind]
        best = ok[-1] if ok else None
        later_bad = [e for e in bad if not best or e["turn"] > best["turn"]]
        if best:
            visuals[label[kind]] = {"data": best["data"], "from_turn": best["turn"], "origin": best["origin"],
                                    "versions": len(ok)}
        if later_bad:
            last = later_bad[-1]
            entry = visuals.setdefault(label[kind], {"data": None, "from_turn": None, "origin": None, "versions": 0})
            entry["unparsed"] = {"raw": last["raw"], "turn": last["turn"], "origin": last["origin"]}
            warnings.append(f"{label[kind].capitalize()} DATA in {last['origin']} (turn {last['turn']}) could not be read as data; "
                            "its text is kept unparsed in the record" + (", next to the last version that could be read." if best else "."))
    unknown = [e for e in data["failed"] if not e["kind"]]
    for e in unknown:
        warnings.append(f"A DATA object of unknown type in {e['origin']} (turn {e['turn']}) could not be read; it is kept unparsed in the record.")
    if unknown:
        visuals["unparsed_other"] = [{"raw": e["raw"], "turn": e["turn"], "origin": e["origin"]} for e in unknown]
    return visuals


# ---------------------------------------------------------------- stages
def stage_sections(turns):
    """Every '## N.x' section in assistant turns, in order. A section ends at the next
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
            heading = re.sub(r"^#+\s*(?:[^\w\s#][^\w\s]*\s*)?", "", h.group(0)).strip()
            out.append({"stage": int(h.group(2)), "id": f"{h.group(2)}.{h.group(3)}", "heading": heading,
                        "text": text[h.start():end].rstrip(), "turn": idx,
                        "partial": bool(PARTIAL.search(heading.split(" ", 1)[1] if " " in heading else ""))})
    return out


def strip_wording(text):
    """Remove the fixed conversational wording the specification adds: the notation
    key, 'Expand:' offers, the closing question, and the Stage 5 menu."""
    lines = text.split("\n")
    head = STAGE_HEAD.match(lines[0]) if lines else None
    if head and WHATS_NEXT.search(lines[0]):
        rest = next((i for i, l in enumerate(lines[1:], 1) if l.startswith("#")), None)
        lines = lines[rest:] if rest else []
    lines = [l for l in lines if not LEGEND.search(l) and not EXPAND_LINE.match(l)]
    while lines and (not lines[-1].strip() or ((CLOSING.match(lines[-1]) or CLOSING_ANY.search(lines[-1])) and "?" in lines[-1])):
        lines.pop()
    return "\n".join(lines).strip()


def build_stages(sections):
    by_id = {}
    for s in sections:
        by_id.setdefault(s["id"], []).append(s)
    stages = {}
    for sid in sorted(by_id, key=lambda x: tuple(int(p) for p in x.split("."))):
        vs = by_id[sid]
        full = [i for i, v in enumerate(vs) if not v["partial"]]
        base = full[-1] if full else 0
        b = vs[base]
        text = strip_wording(b["text"])
        updates = [{"turn": v["turn"], "heading": v["heading"], "text": strip_wording(v["text"])} for v in vs[base + 1:]]
        updates = [u for u in updates if u["text"]]
        if not text and not updates:
            continue
        stages.setdefault(str(b["stage"]), []).append({
            "id": sid, "heading": b["heading"], "turn": b["turn"], "text": text, "updates": updates,
            "versions": [{"turn": v["turn"], "heading": v["heading"], "partial": v["partial"], "text": v["text"]} for v in vs],
        })
    return stages


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]


def later_revisions(turns, sections):
    """Turns that may revise a stage after it was printed, without printing it again.
    Heuristic: reported for the reader to check in the transcript, never acted on."""
    printed, first = {}, {}
    for s in sections:
        printed.setdefault(s["turn"], set()).add(s["stage"])
        first[s["stage"]] = min(first.get(s["stage"], s["turn"]), s["turn"])
    if not first:
        return {}
    last_stage_turn = max(s["turn"] for s in sections)

    def tools_of(idx):
        # Tool calls made before a reply's text are filed under the user turn before it.
        prev = turns[idx - 1]["tools"] if idx and turns[idx - 1]["role"] == "user" else []
        return set(turns[idx]["tools"]) | set(prev)

    # The assessment is over once, after the last stage, another tool is invoked or the debrief starts.
    end = next((i for i in range(last_stage_turn + 1, len(turns)) if turns[i]["role"] == "assistant"
                and ("Skill" in tools_of(i) or DEBRIEF.search(turns[i]["text"]))), len(turns))
    found = {}
    for idx, t in enumerate(turns[:end]):
        if t["role"] != "assistant" or tools_of(idx) & VISUAL_TOOLS:
            continue
        st = STATUS_LINE.search(t["text"])
        if not st:
            continue
        cur = int(st.group(2))
        here = printed.get(idx, set())
        # (a) the stage still open: revised between its print and the next stage's print
        if cur in first and idx > first[cur] and cur not in here and all(idx < first[n] for n in first if n > cur):
            if REVISED_EN.search(t["text"]) or REVISED_HE.search(t["text"]):
                found.setdefault(cur, set()).add(idx)
        # (b) an earlier stage, named in a sentence that reports a change already made
        if idx > last_stage_turn:
            continue
        for sent in sentences(t["text"]):
            if CONDITIONAL.search(sent):
                continue
            if not (DONE_CHANGE.search(sent) or REVISED_HE.search(sent)):
                continue
            for m in re.finditer(r"(?:Stage|שלב)\s*([0-6])\b", sent):
                n = int(m.group(1))
                if n < cur and n not in here and n in first and idx > first[n]:
                    found.setdefault(n, set()).add(idx)
    return {n: sorted(v) for n, v in found.items()}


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


# Markdown as the stages use it: headings, paragraphs, nested lists, pipe tables
# (with <br> in cells), block quotes, rules, code, and inline bold / italic / code.
LIST_ITEM = re.compile(r"^(\s*)([-*+•]|\d+[.)])\s+(.*)$")
TABLE_SEP = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")


def inline(s, lang):
    s = html.escape(s, quote=False)
    s = re.sub(r"&lt;br\s*/?&gt;", "<br>", s, flags=re.I)
    codes = []
    s = re.sub(r"`([^`]+)`", lambda m: codes.append(m.group(1)) or f"\x00{len(codes) - 1}\x00", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?=[^\s*])(.+?)(?<=[^\s*])\*(?![\w*])", r"<em>\1</em>", s)
    s = re.sub(r"(?<![\w])_(?=\S)(.+?)(?<=\S)_(?![\w])", r"<em>\1</em>", s)
    names = {k[0]: k[2] for k in KEY[lang] if k[0]}
    s = re.sub(r"〰️?", f'<span class="mk" title="{names["〰️"]}">〰️</span>', s)
    s = s.replace("💭", f'<span class="mk" title="{names["💭"]}">💭</span>')
    return re.sub(r"\x00(\d+)\x00", lambda m: f"<code>{codes[int(m.group(1))]}</code>", s)


def cells(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    return [c.strip() for c in re.split(r"(?<!\\)\|", line)]


def md_html(md, lang, ctx):
    lines, out, i, para = md.split("\n"), [], 0, []

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(x.strip() for x in para), lang) + "</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        if not line.strip():
            flush(); i += 1; continue
        if line.strip().startswith("```"):
            flush()
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith("```"):
                j += 1
            out.append("<pre><code>" + html.escape("\n".join(lines[i + 1:j])) + "</code></pre>")
            i = j + 1; continue
        h = HEADING.match(line)
        if h:
            flush()
            level = min(6, max(3, len(h.group(1)) + 1))
            text = h.group(2).strip()
            ctx["last_heading"] = re.sub(r"^[^\w]+", "", re.sub(r"[*_`]", "", text))
            out.append(f"<h{level}>{inline(text, lang)}</h{level}>")
            i += 1; continue
        if re.match(r"^\s*(---|\*\*\*|___)\s*$", line):
            flush(); out.append("<hr>"); i += 1; continue
        if line.lstrip().startswith("|") and i + 1 < len(lines) and TABLE_SEP.match(lines[i + 1]):
            flush()
            head = cells(line)
            rows = []
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                rows.append(cells(lines[j])); j += 1
            label = html.escape(ctx.get("last_heading") or UI[lang]["table"], quote=True)
            wide = ' class="wide"' if len(head) >= 3 else ""
            t = [f'<div class="table-wrap" role="region" tabindex="0" aria-label="{label}"><table{wide}><thead><tr>']
            t += [f'<th scope="col">{inline(c, lang)}</th>' for c in head]
            t.append("</tr></thead><tbody>")
            for r in rows:
                r = (r + [""] * len(head))[:max(len(head), len(r))]
                t.append("<tr>" + "".join(f"<td>{inline(c, lang)}</td>" for c in r) + "</tr>")
            t.append("</tbody></table></div>")
            out.append("".join(t))
            i = j; continue
        if line.lstrip().startswith(">"):
            flush()
            q = []
            while i < len(lines) and lines[i].lstrip().startswith(">"):
                q.append(re.sub(r"^\s*>\s?", "", lines[i])); i += 1
            out.append("<blockquote>" + md_html("\n".join(q), lang, ctx) + "</blockquote>")
            continue
        if LIST_ITEM.match(line):
            flush()
            i = render_list(lines, i, out, lang)
            continue
        para.append(line)
        i += 1
    flush()
    return "\n".join(out)


def render_list(lines, i, out, lang):
    """Nested lists by indentation. Lines indented under an item continue it."""
    stack = []  # (indent, tag)
    while i < len(lines):
        line = lines[i]
        m = LIST_ITEM.match(line)
        if not line.strip():
            nxt = next((l for l in lines[i + 1:] if l.strip()), "")
            if LIST_ITEM.match(nxt) or (stack and len(nxt) - len(nxt.lstrip()) > stack[-1][0]):
                i += 1; continue
            break
        if not m:
            indent = len(line) - len(line.lstrip())
            if stack and indent > stack[-1][0]:
                out[-1] = out[-1][:-5] + " " + inline(line.strip(), lang) + "</li>"
                i += 1; continue
            break
        indent, marker, body = len(m.group(1).expandtabs(4)), m.group(2), m.group(3)
        tag = "ol" if marker[0].isdigit() else "ul"
        while stack and indent < stack[-1][0]:
            out.append(f"</{stack.pop()[1]}></li>")
        if stack and indent > stack[-1][0]:
            out[-1] = out[-1][:-5]
            stack.append((indent, tag)); out.append(f"<{tag}>")
        elif not stack:
            stack.append((indent, tag)); out.append(f"<{tag}>")
        elif stack[-1][1] != tag:
            out.append(f"</{stack.pop()[1]}>")
            stack.append((indent, tag)); out.append(f"<{tag}>")
        out.append(f"<li>{inline(body, lang)}</li>")
        i += 1
    while stack:
        tag = stack.pop()[1]
        out.append(f"</{tag}>" + ("</li>" if stack else ""))
    return i


CSS = """
:root{--bg:#fff;--fg:#1d2329;--muted:#5b6670;--line:#d5dbe1;--soft:#f3f5f7;--head:#e9eef3;--accent:#24507a;--note:#fff6e0;--note-line:#e0b955;--upd:#eef4fa}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#15191d;--fg:#e4e8ec;--muted:#a3adb7;--line:#38414a;--soft:#1d2328;--head:#252d35;--accent:#8fb8e0;--note:#2e2716;--note-line:#8a7232;--upd:#1c2733}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans","Noto Sans Hebrew","Arial Hebrew",Arial,sans-serif,"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji"}
.page{max-width:52rem;margin:0 auto;padding:2rem 1rem 4rem}
header.doc{border-bottom:2px solid var(--fg);padding-bottom:1rem;margin-bottom:1.5rem}
header.doc h1{font-size:1.9rem;line-height:1.25;margin:.2rem 0 .4rem}
.kicker{color:var(--muted);font-size:.85rem;letter-spacing:.04em;text-transform:uppercase;margin:0}
.meta{color:var(--muted);font-size:.9rem;margin:.2rem 0}
.key{display:flex;flex-wrap:wrap;gap:.3rem 1.2rem;margin:.8rem 0 0;padding:0;list-style:none;font-size:.9rem;color:var(--muted)}
.key b{color:var(--fg);font-weight:600}
button.print{margin-top:.9rem;font:inherit;font-size:.9rem;padding:.4rem .9rem;border:1px solid var(--line);border-radius:6px;background:var(--soft);color:var(--fg);cursor:pointer}
button.print:focus-visible,a:focus-visible,.table-wrap:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
nav.toc{background:var(--soft);border:1px solid var(--line);border-radius:8px;padding:.8rem 1.2rem;margin:0 0 2rem}
nav.toc h2{font-size:1rem;margin:0 0 .4rem}
nav.toc ol{margin:0;padding:0;list-style:none}
nav.toc li{margin:.15rem 0}
a{color:var(--accent)}
section.stage{margin:0 0 3rem}
section.stage>h2{font-size:1.5rem;line-height:1.3;margin:0 0 .3rem;padding-bottom:.35rem;border-bottom:1px solid var(--line)}
section.stage>h2 .num{color:var(--muted);font-weight:500}
h3{font-size:1.2rem;line-height:1.35;margin:1.6rem 0 .5rem}
h4{font-size:1.05rem;margin:1.4rem 0 .4rem}
h5,h6{font-size:1rem;margin:1.2rem 0 .3rem}
p{margin:.6rem 0}
ul,ol{margin:.5rem 0;padding-inline-start:1.5rem}
li{margin:.2rem 0}
li>ul,li>ol{margin:.2rem 0}
blockquote{margin:.8rem 0;padding:.2rem 1rem;border-inline-start:3px solid var(--line);color:var(--fg);background:var(--soft)}
code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.9em}
pre{white-space:pre-wrap;background:var(--soft);padding:.8rem;border-radius:6px}
.table-wrap{overflow-x:auto;margin:1rem 0;border:1px solid var(--line);border-radius:6px}
table{border-collapse:collapse;width:100%;font-size:.92rem;line-height:1.5}
th,td{padding:.5rem .65rem;vertical-align:top;text-align:start;border-bottom:1px solid var(--line)}
th{background:var(--head);font-weight:600;white-space:nowrap}
tbody tr:nth-child(even) td{background:var(--soft)}
tbody tr:last-child td{border-bottom:0}
td:first-child{font-weight:500}
.mk{cursor:help}
.note{background:var(--note);border-inline-start:4px solid var(--note-line);padding:.55rem .9rem;margin:.6rem 0 1rem;font-size:.92rem;border-radius:4px}
.update{background:var(--upd);border-inline-start:4px solid var(--accent);padding:.2rem 1rem .4rem;margin:1rem 0;border-radius:4px}
.update-label{font-size:.82rem;font-weight:600;color:var(--accent);text-transform:uppercase;letter-spacing:.04em;margin:.5rem 0 0}
.missing{color:var(--muted);font-style:italic}
footer.doc{border-top:1px solid var(--line);margin-top:3rem;padding-top:1rem;color:var(--muted);font-size:.85rem}
footer.doc p{margin:.2rem 0}
@media (max-width:40rem){.page{padding:1.2rem 1rem 3rem}header.doc h1{font-size:1.5rem}section.stage>h2{font-size:1.3rem}table.wide{min-width:40rem}}
@page{size:A4;margin:16mm 15mm}
@media print{
:root{--bg:#fff;--fg:#000;--muted:#444;--line:#bbb;--soft:#f4f4f4;--head:#e8e8e8;--accent:#1d3f61;--note:#fff;--note-line:#999;--upd:#fff}
body{font-size:10.5pt;line-height:1.45}
.page{max-width:none;padding:0}
button.print,nav.toc{display:none}
section.stage{break-before:page;margin:0}
section.stage:first-of-type{break-before:auto}
h2,h3,h4{break-after:avoid}
.table-wrap{overflow:visible;border:0;border-radius:0}
table{font-size:9pt;border:1px solid var(--line)}
th,td{border:1px solid var(--line)}
thead{display:table-header-group}
tr,li,blockquote{break-inside:avoid}
table.wide{min-width:0}
th{white-space:normal}
a{color:inherit;text-decoration:none}
}
"""


def esc(s):
    return html.escape(s or "", quote=True)


def write_html(record, path):
    lang = record["language"]
    L, names = UI[lang], STAGE_NAMES[lang]
    ctx = {}
    toc, body = [], []
    for n in range(7):
        k = str(n)
        sid = f"stage-{n}"
        toc.append(f'<li><a href="#{sid}">{L["stage"]} {n} · {esc(names[n])}</a></li>')
        part = [f'<section class="stage" id="{sid}" aria-labelledby="{sid}-h">',
                f'<h2 id="{sid}-h"><span class="num">{L["stage"]} {n} ·</span> {esc(names[n])}</h2>']
        revs = record["later_revisions"].get(k)
        if revs:
            t = ", ".join(map(str, revs))
            part.append(f'<p class="note" role="note">{esc((L["revised_pl"] if len(revs) > 1 else L["revised"]).format(t=t))}</p>')
        secs = record["stages"].get(k)
        if not secs:
            part.append(f'<p class="missing">{L["missing"]}</p>')
        for s in secs or []:
            if s["text"]:
                part.append(md_html(s["text"], lang, ctx))
            for u in s["updates"]:
                part.append(f'<div class="update"><p class="update-label">{L["update"]} · {L["turn"]} {u["turn"]}</p>'
                            + md_html(u["text"], lang, ctx) + "</div>")
        part.append("</section>")
        body.append("\n".join(part))
    key = "".join(f"<li><b>{esc(sym)}</b> = {esc(desc)}</li>" for _, sym, desc in KEY[lang])
    date = record["exported_at"][:10]
    doc = f"""<!doctype html>
<html lang="{lang}" dir="{'rtl' if lang == 'he' else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(record['title'])} — {L['record']}</title>
<style>{CSS}</style>
</head>
<body>
<div class="page">
<header class="doc">
<p class="kicker">InSites · {L['record']}</p>
<h1>{esc(record['title'])}</h1>
<p class="meta">{L['printed']} {L['exported']} {date} · {record['turn_count']} {L['turns']}</p>
<ul class="key" aria-label="{L['key']}">{key}</ul>
<button class="print" type="button" onclick="window.print()">{L['print']}</button>
</header>
<nav class="toc" aria-labelledby="toc-h"><h2 id="toc-h">{L['contents']}</h2><ol start="0">{''.join(toc)}</ol></nav>
<main>
{chr(10).join(body)}
</main>
<footer class="doc">
<p>{L['prov']} · sha256 {record['sha256'][:12]}… · {record['schema']} · {esc(record['exported_at'])}</p>
<p>{L['more']}</p>
</footer>
</div>
</body>
</html>
"""
    open(path, "w", encoding="utf-8").write(doc)


def pick_title(visuals, stages, ai_title):
    dash = (visuals.get("dashboard") or {}).get("data") or {}
    name = (dash.get("asset") or {}).get("name") if isinstance(dash, dict) else None
    if name:
        return name, "dashboard"
    kg = (visuals.get("kg") or {}).get("data") or {}
    for node in (kg.get("nodes") or []) if isinstance(kg, dict) else []:
        if str(node.get("type", "")).lower() in ("heritage asset", "נכס מורשת") and node.get("name"):
            return node["name"], "knowledge graph"
    first = (stages.get("0") or [{}])[0].get("heading") or ""
    sub = first.split(":", 1)[1].strip() if ":" in first else ""
    if sub:
        return sub, "stage 0 heading"
    if ai_title:
        return ai_title, "conversation title"
    return "InSites assessment", "default"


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
    turns, data, ai_title = walk(rows, warnings)
    read_published(data)
    visuals = pick_visuals(data, warnings)

    sections = stage_sections(turns)
    stages = build_stages(sections)
    missing = [str(n) for n in range(7) if str(n) not in stages]
    if missing:
        warnings.append("No section heading found for stage(s): " + ", ".join(missing) + ".")
    for k in sorted(stages, key=int):
        for s in stages[k]:
            if s["updates"]:
                warnings.append(f"Section {s['id']} was reprinted in part (turn{'s' if len(s['updates']) > 1 else ''} "
                                f"{', '.join(str(u['turn']) for u in s['updates'])}); the record shows the text of turn {s['turn']} "
                                "followed by each partial reprint, not a merged version.")
    revisions = later_revisions(turns, sections)
    for n in sorted(revisions):
        t = revisions[n]
        warnings.append(f"Stage {n} may have been revised after it was printed, in turn{'s' if len(t) > 1 else ''} "
                        f"{', '.join(map(str, t))}; the record shows it as printed. Check the transcript.")

    stage_text = " ".join(s["text"] for v in stages.values() for s in v)
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    sha = hashlib.sha256(raw).hexdigest()
    title, title_source = pick_title(visuals, stages, ai_title)
    record = {
        "schema": SCHEMA, "exported_at": now, "session_file": path, "sha256": sha,
        "title": title, "title_source": title_source, "conversation_title": ai_title,
        "language": lang_of(stage_text or " ".join(t["text"] for t in turns)),
        "turn_count": len(turns), "stages_found": sorted(stages, key=int),
        "stages": stages, "later_revisions": {str(n): v for n, v in revisions.items()},
        "visuals": visuals, "warnings": warnings,
    }
    name = a.name or f"insites-{datetime.date.today().isoformat()}-{os.path.basename(path)[:8]}"
    os.makedirs(a.out, exist_ok=True)
    out = {k: os.path.join(a.out, f"{name}-{k}") for k in ("transcript.md", "record.json", "record.html")}
    write_transcript(turns, out["transcript.md"], {"title": title, "exported_at": now, "session_file": path, "sha256": sha})
    json.dump(record, open(out["record.json"], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    write_html(record, out["record.html"])

    print(f"session file : {path} ({len(raw):,} bytes, {len(rows)} records)")
    print(f"turns        : {len(turns)}  (user {sum(t['role'] == 'user' for t in turns)}, assistant {sum(t['role'] == 'assistant' for t in turns)})")
    print(f"title        : {title} (from the {title_source})")
    print(f"stages found : {', '.join(record['stages_found']) or 'none'}")
    for n in record["stages_found"]:
        print(f"   stage {n}: " + "; ".join(
            f"{s['id']} (turn {s['turn']}" + (f", then partial reprints in {', '.join(str(u['turn']) for u in s['updates'])}" if s["updates"] else "") + ")"
            for s in stages[n]))
    vis = [f"{k} from turn {v['from_turn']} ({v['origin']})" if v.get("data") is not None else f"{k}: unparsed only"
           for k, v in visuals.items() if isinstance(v, dict)]
    print("visuals      : " + (", ".join(vis) or "none"))
    print("warnings     :" + ("" if warnings else " none"))
    for w in warnings:
        print("   - " + w)
    for k, p in out.items():
        print(f"wrote        : {os.path.abspath(p)}")


if __name__ == "__main__":
    main()
