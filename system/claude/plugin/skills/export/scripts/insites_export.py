#!/usr/bin/env python3
"""InSites session export — record schema 0.4.

Copies an InSites assessment conversation out of the saved session file,
mechanically, without the model retyping anything. Produces <name>.zip:
  index.html        the stages as printed, readable, printable to PDF, with
                    links to everything else in the package
  transcript.html   the whole conversation, one anchor per message
  transcript.md     the same, as plain text for processing
  record.json       the messages table, every stage section with all its
                    printed versions, the knowledge-graph / dashboard DATA,
                    the run details, the tool calls per message, the package
                    listing and warnings
  DATA.md           what each file and field holds (copied from next to this script)
  sources/          the files the user attached
  artifacts/        the pages published as artifacts, as they stand
  files/            files sent to the user, written or put in the outputs folder
  images/           images the model looked at
  agents/           the reports agents returned
  session/          with --include-session: the session file, minus system-prompt and memory rows
and <name>-record.html, a copy of index.html to view on its own.

Usage:
  python3 -I insites_export.py [--session PATH] [--name NAME] [--out DIR] [--include-session]

Nothing here interprets the assessment. Every text field is copied from the
session file. What the script removes is fixed conversational wording that the
specification prescribes (closing questions, the notation key, the Stage 5
menu); what it cannot copy faithfully is reported as a warning. It never
merges a correction into earlier text: a partial reprint is shown after the
text it updates, labelled with its turn.

Python 3 standard library only.
"""
import argparse, base64, datetime, glob, hashlib, html, json, os, re, shutil, subprocess, sys, zipfile

SCHEMA = "insites-record/0.4"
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
               key="Notation", update="Update", turn="message", printed="As printed in the conversation.",
               revised="This stage may have been revised later in the conversation, in message {t}. The text below is as printed; check that message in the transcript.",
               revised_pl="This stage may have been revised later in the conversation, in messages {t}. The text below is as printed; check those messages in the transcript.",
               prov="Copied verbatim from the session file", exported="Exported", turns="messages",
               msg_line="Message {m} · after user message {u}", msg_only="Message {m}",
               how="Each section shows the message it was printed in and the user's message before it; the links open the transcript.",
               agents="Agent reports", session="Session file (raw)",
               more="Earlier versions, warnings and the graph and dashboard data are in the record JSON.",
               missing="Not found in the conversation.", table="Table",
               package="In this package", transcript="Transcript", data="Record (JSON)", kg="Knowledge graph",
               dashboard="Dashboard", after="After the assessment", artifacts="Published artifacts", files="Files sent in the conversation",
               sources="Sources", images="Images the model looked at", not_kept="not in the package: the file was no longer in the workspace",
               online="opens on claude.ai", back="Stage record", model="Model", plugin="InSites plugin"),
    "he": dict(record="דוח שלבים", stage="שלב", print="הדפסה / שמירה כ-PDF", contents="תוכן העניינים",
               key="סימון", update="עדכון", turn="הודעה", printed="כפי שהודפס בשיחה.",
               revised="ייתכן שהשלב תוקן בהמשך השיחה, בהודעה {t}. הנוסח כאן הוא כפי שהודפס; כדאי לבדוק את ההודעה הזו בתמליל.",
               revised_pl="ייתכן שהשלב תוקן בהמשך השיחה, בהודעות {t}. הנוסח כאן הוא כפי שהודפס; כדאי לבדוק את ההודעות האלה בתמליל.",
               prov="הועתק כלשונו מקובץ השיחה", exported="יוצא", turns="הודעות",
               msg_line="הודעה {m} · אחרי הודעת משתמש {u}", msg_only="הודעה {m}",
               how="ליד כל סעיף מצוינות ההודעה שבה הודפס והודעת המשתמש שקדמה לה. הקישורים פותחים את התמליל.",
               agents="דוחות סוכנים", session="קובץ השיחה (גולמי)",
               more="גרסאות קודמות, אזהרות ונתוני הגרף והדשבורד נמצאים בקובץ ה-JSON.",
               missing="לא נמצא בשיחה.", table="טבלה",
               package="בחבילה הזו", transcript="תמליל", data="רשומה (JSON)", kg="גרף ידע",
               dashboard="דשבורד", after="אחרי ההערכה", artifacts="ארטיפקטים שפורסמו", files="קבצים שנשלחו בשיחה",
               sources="מקורות", images="תמונות שהמודל צפה בהן", not_kept="לא בחבילה: הקובץ כבר לא היה בסביבת העבודה",
               online="נפתח ב-claude.ai", back="דוח שלבים", model="מודל", plugin="פלאגין InSites"),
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
USER_PATH = re.compile(r"""/mnt/user-data/(?:uploads|attachments)/[^\s"'`<>|)\]]+""")
OUTPUT_PATH = re.compile(r"""/mnt/user-data/outputs/[^\s"'`<>|)\]]+""")
LAUNCHED = re.compile(r"^\s*Async agent launched", re.I)  # the receipt of a background agent, not its report
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".tif", ".tiff", ".bmp")


def short(v, n=300):
    """A tool input value, cut to a readable length for the record."""
    if isinstance(v, str):
        return v if len(v) <= n else v[:n] + f"… [{len(v):,} chars]"
    if isinstance(v, list):
        return [short(x, n) for x in v[:20]] + ([f"… [{len(v)} items]"] if len(v) > 20 else [])
    if isinstance(v, dict):
        return {k: short(x, n) for k, x in v.items()}
    return v


TAG_NAME = re.compile(r"<([a-z][a-z-]*)>")
COMMAND_NAME = re.compile(r"<command-name>(.*?)</command-name>", re.S)
COMMAND_ARGS = re.compile(r"<command-args>(.*?)</command-args>", re.S)
NOTIFICATION = re.compile(r"^\s*<task-notification>.*</task-notification>\s*$", re.S)
NOTE_FIELD = lambda tag: re.compile(rf"<{tag}>(.*?)</{tag}>", re.S)
# Tags whose whole content the harness writes, not the person: a row made only of these is the system's.
SYSTEM_ONLY = re.compile(r"^\s*(?:<(system-reminder|local-command-[a-z]+|task-notification)>.*?</\1>\s*)+$", re.S)
EXPORT_TEXT = {"export", "export documentation", "export session", "ייצא תיעוד", "שמור תיעוד", "ייצוא שיחה"}
WRITE_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
AGENT_TOOLS = {"Agent", "Task"}


def walk(rows, warnings):
    """Return (turns, data, title, run).
    A turn is one message: every user row that is not meta, not a sidechain and not only tool results
    opens its own turn, even when cleaning leaves no text (a command, an attachment only), so no message
    the person sent is dropped and no two replies are joined across it. Tool calls made before a reply's
    text belong to that reply. Each turn carries its row ids, first and last timestamps, author and kind."""
    turns, title, compact, pending, pending_models = [], None, 0, [], []
    data = {"files": {}, "ok": [], "failed": [], "published": {}, "log": {}, "results": {},
            "sources": {}, "images": {}, "sent": {}, "blobs": [], "written": {}, "agents": [],
            "tool_names": {}, "diagnostics": [], "skipped": [], "row_counts": {}, "export_calls": set(), "export_outputs": set()}
    run = {"models": {}, "model_identity": None, "harness_versions": [], "session_ids": [], "started": None, "ended": None}
    counts = data["row_counts"]

    def count(key):
        counts[key] = counts.get(key, 0) + 1

    def new_turn(role, text, o, author, kind, tools=None, **extra):
        turns.append({"role": role, "text": text, "tools": tools or [], "ts": o.get("timestamp"),
                      "ts_last": o.get("timestamp"), "row_ids": [o["uuid"]] if o.get("uuid") else [],
                      "session_id": o.get("sessionId"), "models": [], "author": author, "kind": kind, **extra})
        return turns[-1]

    def touch(turn, o):
        if o.get("uuid") and o["uuid"] not in turn["row_ids"]:
            turn["row_ids"].append(o["uuid"])
        if o.get("timestamp"):
            turn["ts_last"] = o["timestamp"]

    def here():
        # The turn a tool call or attachment belongs to: the open assistant reply, else the next turn.
        return len(turns) - 1 if turns and turns[-1]["role"] == "assistant" else len(turns)

    def user_turn():
        # An attachment belongs to the user turn it came with: the open one, else the next.
        return len(turns) - 1 if turns and turns[-1]["role"] == "user" else len(turns)

    def source(path, how, turn):
        if path and path not in data["sources"]:
            data["sources"][path] = {"path": path, "turn": turn, "how": how}

    def add_models(turn, models):
        # The model(s) that wrote a reply, in the order first seen; one reply may span several session rows.
        # Tool calls left without reply text can end up listed under a user turn; that turn gets no model.
        if turn["role"] != "assistant":
            return
        for m in models:
            if m not in turn["models"]:
                turn["models"].append(m)

    def names_a_file(path):
        # A path in a tool input may be a shell pattern, a variable or a folder rather than a file.
        name = path.rsplit("/", 1)[-1]
        return not re.search(r"[*?\[\]${}]", path) and "." in name.strip(".")

    def flush_pending():
        # Tool calls the model made with no reply text before the next message: a reply of tool calls only.
        nonlocal pending, pending_models, pending_row
        if pending:
            turn = new_turn("assistant", "", pending_row, "model", "tools only", tools=pending)
            add_models(turn, pending_models)
        pending, pending_models, pending_row = [], [], None

    def walk_user(o, blocks):
        count("user rows")
        raw = "\n".join(b.get("text", "") for b in blocks if b.get("type") == "text")
        results = [b for b in blocks if b.get("type") == "tool_result"]
        media = [b for b in blocks if b.get("type") in ("image", "document")]
        for b in results:
            c = b.get("content")
            txt = c if isinstance(c, str) else " ".join(x.get("text", "") for x in (c or []) if isinstance(x, dict))
            tid = b.get("tool_use_id")
            data["results"][tid] = txt
            if tid in data["export_calls"]:  # an earlier export: its own outputs are not files of the session
                # 0.1.10 and later print "wrote : <path>  (<size>)"; earlier versions printed the path alone.
                data["export_outputs"].update(os.path.basename(p.strip())
                                              for p in re.findall(r"^wrote\s*:\s*(.+?)(?:\s{2,}\(.*)?\s*$", txt, re.M))
            if data["tool_names"].get(tid) in AGENT_TOOLS and txt.strip() and not LAUNCHED.match(txt):
                data["agents"].append({"turn": here(), "via": data["tool_names"][tid], "id": tid, "summary": None, "text": txt})
        text = clean(raw)
        if results and not text and not media:
            count("user rows: tool results only")
            for b in results:  # the person's answer to a question the model asked with a tool
                if data["tool_names"].get(b.get("tool_use_id")) == "AskUserQuestion":
                    flush_pending()
                    new_turn("user", data["results"][b["tool_use_id"]], o, "person", "answer")
            return
        flush_pending()
        n = len(turns)
        for m in USER_PATH.finditer(raw):
            source(m.group(0), "attached", n)
        for b in media:
            src = b.get("source") or {}
            if src.get("type") == "base64" and src.get("data"):
                data["blobs"].append({"turn": n, "kind": b.get("type"), "media_type": src.get("media_type"),
                                      "data": src["data"], "name": (b.get("title") or b.get("name"))})
        command = COMMAND_NAME.search(raw)
        extra = {}
        if command:
            name = command.group(1).strip()
            args = COMMAND_ARGS.search(raw)
            args = args.group(1).strip() if args else ""
            line = (name if name.startswith("/") else "/" + name) + (" " + args if args else "")
            text, author, kind = (line + ("\n\n" + text if text else "")), "person", "command"
            extra["command"] = name.lstrip("/")
        elif NOTIFICATION.match(raw):
            text, author, kind = raw.strip(), "system", "notification"
            result = NOTE_FIELD("result").search(raw)
            if result and result.group(1).strip():
                summary = NOTE_FIELD("summary").search(raw)
                task = NOTE_FIELD("task-id").search(raw)
                data["agents"].append({"turn": n, "via": "task-notification", "id": task.group(1).strip() if task else None,
                                       "summary": summary.group(1).strip() if summary else None, "text": result.group(1).strip()})
        elif SYSTEM_ONLY.match(raw) and not media:
            author, kind = "system", "system output"   # text stays as cleaned: nothing of the system's text is copied
        else:
            author, kind = "person", ("text" if text else "attachment only" if media else "empty after cleaning")
        if (command and (extra["command"].split(":")[-1] == "export")) or text.strip().lower() in EXPORT_TEXT:
            extra["export_request"] = True
        if not clean(raw):
            data["diagnostics"].append({"turn": n, "ts": o.get("timestamp"), "row_id": o.get("uuid"), "kind": kind,
                                        "tags": sorted(set(TAG_NAME.findall(raw))), "blocks": [b.get("type") for b in blocks],
                                        "chars": len(raw)})
        new_turn("user", text, o, author, kind, **extra)

    def skipped(o, reason):
        # A user row left out of the transcript: its shape, never its content, so a dropped message can be traced.
        cont = (o.get("message") or {}).get("content")
        blocks = [{"type": "text", "text": cont}] if isinstance(cont, str) else [b for b in (cont or []) if isinstance(b, dict)]
        raw = "\n".join(b.get("text", "") for b in blocks if b.get("type") == "text")
        count(f"user rows skipped: {reason}")
        data["skipped"].append({"reason": reason, "ts": o.get("timestamp"), "row_id": o.get("uuid"),
                                "tags": sorted(set(TAG_NAME.findall(raw))), "blocks": [b.get("type") for b in blocks],
                                "chars": len(raw), "text_left_after_cleaning": bool(clean(raw))})

    pending_row = None
    for o in rows:
        t = o.get("type")
        count(f"rows of type {t}")
        if t == "user" and (o.get("isSidechain") or o.get("isMeta") or o.get("isCompactSummary")):
            skipped(o, "sidechain" if o.get("isSidechain") else "meta" if o.get("isMeta") else "compaction summary")
        if t == "ai-title" and o.get("aiTitle"):
            title = o["aiTitle"]
        if t == "attachment":
            a = o.get("attachment") or {}
            if a.get("type") == "model" and (a.get("identity") or {}).get("modelId"):
                run["model_identity"] = a["identity"]
            if a.get("type") == "file" and a.get("filename"):
                source(a["filename"], "attached", user_turn())
            for m in a.get("mentions") or []:
                source(m, "attached", user_turn())
            continue
        if t not in ("user", "assistant") or o.get("isSidechain") or o.get("isMeta"):
            continue
        if o.get("timestamp"):
            run["started"] = run["started"] or o["timestamp"]
            run["ended"] = o["timestamp"]
        if o.get("version") and o["version"] not in run["harness_versions"]:
            run["harness_versions"].append(o["version"])
        if o.get("sessionId") and o["sessionId"] not in run["session_ids"]:
            run["session_ids"].append(o["sessionId"])
        if o.get("isCompactSummary"):
            compact += 1
            continue
        msg = o.get("message") or {}
        if t == "assistant" and msg.get("model"):
            run["models"][msg["model"]] = run["models"].get(msg["model"], 0) + 1
        cont = msg.get("content")
        blocks = [{"type": "text", "text": cont}] if isinstance(cont, str) else (cont or [])
        blocks = [b for b in blocks if isinstance(b, dict)]
        if t == "user":
            walk_user(o, blocks)
            continue
        count("assistant rows")
        texts, tools = [], []
        for b in blocks:
            kind = b.get("type")
            if kind == "text":
                texts.append(b.get("text", ""))
            elif kind == "tool_use":
                name, inp = b.get("name", "?"), b.get("input") or {}
                tools.append(name)
                idx = here()
                data["tool_names"][b.get("id")] = name
                data["log"].setdefault(idx, []).append({"id": b.get("id"), "tool": name, "input": short(inp)})
                exporting = name == "Bash" and isinstance(inp, dict) and "insites_export" in str(inp.get("command", ""))
                if exporting:
                    data["export_calls"].add(b.get("id"))
                for v in inp.values() if isinstance(inp, dict) and not exporting else []:
                    s = v if isinstance(v, str) else json.dumps(v)
                    for m in USER_PATH.finditer(s):
                        if names_a_file(m.group(0)):
                            source(m.group(0), "attached", idx)  # a file the user uploaded, first named here
                    for m in OUTPUT_PATH.finditer(s):
                        if names_a_file(m.group(0)):
                            data["written"].setdefault(m.group(0), idx)  # a file the model put in the outputs folder
                p = inp.get("file_path") or inp.get("notebook_path") if isinstance(inp, dict) else None
                full = (p if os.path.isabs(p) else os.path.join(o.get("cwd") or "", p)) if p else None
                if name == "Read" and p and p.lower().endswith(IMAGE_EXT) and not USER_PATH.match(p):
                    data["images"].setdefault(full, idx)
                if name in WRITE_TOOLS and full:
                    data["written"].setdefault(full, idx)
                if name == "SendUserFile":
                    for f in inp.get("files") or []:
                        data["sent"].setdefault(f if os.path.isabs(f) else os.path.join(o.get("cwd") or "", f), idx)
                if name == "SendUserMessage" and isinstance(inp.get("message"), str):
                    texts.append(inp["message"])  # what the person was shown, copied from the tool input
                replay(b, data, idx, o.get("cwd"), warnings)
        text = clean("\n".join(texts))
        if not text and not tools:
            continue
        mdl = [msg["model"]] if msg.get("model") else []
        if turns and turns[-1]["role"] == "assistant":
            # Same reply, continued over another row: no user row came in between.
            if text:
                turns[-1]["text"] = (turns[-1]["text"] + "\n\n" + text).strip()
            turns[-1]["tools"] += tools
            add_models(turns[-1], mdl)
            touch(turns[-1], o)
        elif not text:
            pending_row = pending_row or o
            pending += tools
            pending_models += mdl
        else:
            turn = new_turn("assistant", text, pending_row or o, "model", "text", tools=pending + tools)
            add_models(turn, pending_models + mdl)
            touch(turn, o)
            pending, pending_models, pending_row = [], [], None
    flush_pending()  # tool calls still running when the session file was read, e.g. this export
    if compact:
        warnings.append(f"{compact} compaction summary message(s) skipped; original messages before them are kept in the file and exported.")
    return turns, data, title, run


def replay(block, data, turn_idx, cwd, warnings):
    """Rebuild written files from Write / Edit / Artifact-edits, note published files, and scan for DATA."""
    files = data["files"]
    name, inp = block.get("name"), block.get("input") or {}
    path = inp.get("file_path")
    if name == "Artifact" and path:
        full = path if os.path.isabs(path) else os.path.join(cwd or "", path)
        data["published"][full] = {"turn": turn_idx, "id": block.get("id")}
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
    for full, pub in data["published"].items():
        turn = pub["turn"]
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
        if not lit or ":" not in lit:
            continue  # not an object with data, e.g. part of a sed or grep pattern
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
            warnings.append(f"{label[kind].capitalize()} DATA in {last['origin']} (message {last['turn']}) could not be read as data; "
                            "its text is kept unparsed in the record" + (", next to the last version that could be read." if best else "."))
    unknown = [e for e in data["failed"] if not e["kind"]]
    for e in unknown:
        warnings.append(f"A DATA object of unknown type in {e['origin']} (message {e['turn']}) could not be read; it is kept unparsed in the record.")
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
        for i, v in enumerate(vs):  # the part each printed version plays in the record (rule, not judgement)
            v["role"] = "superseded" if i < base else "base" if i == base else "update"
            if i >= base and not strip_wording(v["text"]):
                v["role"] = "empty"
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
        # A reply's own tool calls, and those of a tool-calls-only message just before it.
        prev = turns[idx - 1]["tools"] if idx and turns[idx - 1].get("kind") == "tools only" else []
        return set(turns[idx]["tools"]) | set(prev)

    # The assessment is over once, after the last stage, the user runs a command, another tool is
    # invoked or the debrief starts.
    end = next((i for i in range(last_stage_turn + 1, len(turns))
                if turns[i].get("kind") == "command" or (turns[i]["role"] == "assistant"
                and ("Skill" in tools_of(i) or DEBRIEF.search(turns[i]["text"])))), len(turns))
    found = {}
    for idx, t in enumerate(turns[:end]):
        if t["role"] != "assistant" or tools_of(idx) & VISUAL_TOOLS:
            continue
        st = STATUS_LINE.search(t["text"])
        if not st:
            continue
        cur = int(st.group(2))
        here = printed.get(idx, set())
        open_hit = False
        for sent in sentences(t["text"]):
            named = {int(m.group(1)) for m in re.finditer(r"(?:Stage|שלב)\s*([0-6])\b", sent)}
            # A revision sentence that names no stage, or names the open one, is about the open stage.
            if (REVISED_EN.search(sent) or REVISED_HE.search(sent)) and (not named or cur in named):
                open_hit = True
            # (b) an earlier stage, named in a sentence that reports a change already made
            if CONDITIONAL.search(sent) or not (DONE_CHANGE.search(sent) or REVISED_HE.search(sent)):
                continue
            for n in named:
                if n < cur and n not in here and n in first and idx > first[n]:
                    found.setdefault(n, set()).add(idx)
        # (a) the stage still open: revised between its print and the next stage's print
        if open_hit and cur in first and idx > first[cur] and cur not in here and all(idx < first[n] for n in first if n > cur):
            found.setdefault(cur, set()).add(idx)
    return {n: sorted(v) for n, v in found.items()}


# ---------------------------------------------------------------- output
def lang_of(text):
    return "he" if len(HEB.findall(text)) > len(LAT.findall(text)) else "en"


def speaker(t):
    """The heading of a turn: who wrote it, and its kind when it is not plain text. Fixed wording."""
    who = {"person": "User", "system": "System"}.get(t.get("author"), "Claude")
    kind = t.get("kind")
    return who + (f" · {kind}" if kind and kind != "text" else "")


def placeholder(t):
    """The fixed line shown for a message with no text of its own."""
    return {"attachment only": "[attachment only]", "tools only": "[tool calls only]",
            "system output": "[system output, not copied]",
            "empty after cleaning": "[no text after cleaning; see diagnostics in record.json]"}.get(t.get("kind"), "")


def write_transcript(turns, path, meta):
    lines = [f"# {meta['title'] or 'InSites session'} — transcript", "",
             f"Exported {meta['exported_at']} from `{meta['session_file']}` (sha256 {meta['sha256'][:12]}…). "
             "Text copied verbatim; tool calls listed by name only. Each heading gives the message number, "
             "who wrote it (User, Claude or System) and, when it is not plain text, its kind. See DATA.md.", ""]
    attached = meta.get("attached") or {}
    for i, t in enumerate(turns):
        lines += [f"## [{i}] {speaker(t)}" + (f" · {t['ts']}" if t.get("ts") else "")
                  + (f" · {'+'.join(t['models'])}" if t.get("models") else ""), "", t["text"] or f"*{placeholder(t)}*", ""]
        if attached.get(i):
            lines += [f"*Attached: {', '.join(attached[i])}*", ""]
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
            level = (3 if len(h.group(1)) <= 3 else 4) if ctx.get("flat") else min(6, max(3, len(h.group(1)) + 1))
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
            base = ctx.get("last_heading") or UI[lang]["table"]
            seen = ctx.setdefault("labels", {})
            seen[base] = seen.get(base, 0) + 1
            label = html.escape(base + (f" ({seen[base]})" if seen[base] > 1 else ""), quote=True)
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
main{overflow-wrap:anywhere}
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
.src{font-size:.82rem;color:var(--muted);margin:-.2rem 0 .6rem}
.muted{color:var(--muted)}
.links{margin:.8rem 0 0;font-size:.92rem}
section.appendix{border-top:2px solid var(--line);padding-top:1rem;margin-top:3rem}
section.appendix h2{font-size:1.3rem;margin:0 0 .5rem}
section.appendix h3{font-size:1.05rem;margin:1.2rem 0 .3rem}
article.turn{border-bottom:1px solid var(--line);padding:.6rem 0 1rem}
article.turn>h2{font-size:1rem;margin:.6rem 0 .2rem;color:var(--muted);font-weight:600}
article.turn.user>h2{color:var(--accent)}
.tools{font-size:.82rem;color:var(--muted);margin:.4rem 0 0}
footer.doc{border-top:1px solid var(--line);margin-top:3rem;padding-top:1rem;color:var(--muted);font-size:.85rem}
footer.doc p{margin:.2rem 0}
@media (max-width:40rem){.page{padding:1.2rem 1rem 3rem}header.doc h1{font-size:1.5rem}section.stage>h2{font-size:1.3rem}table.wide{min-width:40rem}}
@page{size:A4;margin:16mm 15mm}
@media print{
:root{--bg:#fff;--fg:#000;--muted:#444;--line:#bbb;--soft:#f4f4f4;--head:#e8e8e8;--accent:#1d3f61;--note:#fff;--note-line:#999;--upd:#fff}
body{font-size:10.5pt;line-height:1.45}
.page{max-width:none;padding:0}
button.print,nav.toc,.links{display:none}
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


def turn_link(n, href=True):
    return f'<a href="transcript.html#t{n}">{n}</a>' if href else str(n)


def where(L, m, u):
    """'Message 11 · after user message 10', both numbers linked to the transcript."""
    template = L["msg_only"] if u is None else L["msg_line"]
    return "".join(turn_link({"{m}": m, "{u}": u}[p]) if p in ("{m}", "{u}") else esc(p)
                   for p in re.split(r"(\{[mu]\})", template))


def linked(template, turns):
    a, _, b = template.partition("{t}")
    return esc(a) + ", ".join(turn_link(n) for n in turns) + esc(b)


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
            part.append(f'<p class="note" role="note">{linked(L["revised_pl"] if len(revs) > 1 else L["revised"], revs)}</p>')
        secs = record["stages"].get(k)
        if not secs:
            part.append(f'<p class="missing">{L["missing"]}</p>')
        shown = None
        for s in secs or []:
            # The line is repeated only when it changes: sections printed together share one.
            src = "" if (s["turn"], s.get("after_user")) == shown else f'<p class="src">{where(L, s["turn"], s.get("after_user"))}</p>'
            shown = (s["turn"], s.get("after_user"))
            if s["text"]:
                first, _, rest = s["text"].partition("\n")
                if HEADING.match(first):  # the line goes under the section's own heading
                    part.append(md_html(first, lang, ctx) + src + md_html(rest, lang, ctx))
                else:
                    part.append(src + md_html(s["text"], lang, ctx))
            for u in s["updates"]:
                part.append(f'<div class="update"><p class="update-label">{L["update"]} · {where(L, u["turn"], u.get("after_user"))}</p>'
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
<p class="meta">{esc(L['how'])}</p>
<button class="print" type="button" onclick="window.print()">{L['print']}</button>
{package_links(record, L)}
</header>
<nav class="toc" aria-labelledby="toc-h"><h2 id="toc-h">{L['contents']}</h2><ol start="0">{''.join(toc)}</ol></nav>
<main>
{chr(10).join(body)}
{package_appendix(record, L)}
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


def package_links(record, L):
    pk = record.get("package") or {}
    items = [("transcript.html", L["transcript"]), ("record.json", L["data"])]
    for key, label in (("kg", L["kg"]), ("dashboard", L["dashboard"])):
        p = (pk.get("visual_pages") or {}).get(key)
        if p:
            items.append((p, label))
    links = " · ".join(f'<a href="{esc(h)}">{esc(t)}</a>' for h, t in items)
    return f'<p class="links" aria-label="{esc(L["package"])}">{links}</p>'


def package_appendix(record, L):
    pk = record.get("package") or {}
    blocks = []
    after = record.get("after_assessment") or []
    if after:
        rows = "".join(f'<li>{L["turn"]} {turn_link(o["turn"])}: <span dir="auto">{esc(" · ".join(o["headings"]))}</span></li>' for o in after)
        blocks.append(f'<h3>{esc(L["after"])}</h3><ul>{rows}</ul>')

    def files(key, title):
        lst = pk.get(key) or []
        if not lst:
            return
        rows = []
        for f in lst:
            name = esc(f["name"])
            item = f'<a href="{esc(f["package_path"])}">{name}</a>' if f.get("package_path") else f'{name} <span class="muted">({esc(L["not_kept"])})</span>'
            if f.get("turn") is not None:
                item += f' · {L["turn"]} {turn_link(f["turn"])}'
            if f.get("url"):
                item += f' · <a href="{esc(f["url"])}">{esc(L["online"])}</a>'
            rows.append(f"<li>{item}</li>")
        blocks.append(f'<h3>{esc(title)}</h3><ul>{"".join(rows)}</ul>')

    files("sources", L["sources"])
    files("artifacts", L["artifacts"])
    files("files", L["files"])
    files("images", L["images"])
    files("agents", L["agents"])
    if pk.get("session"):
        blocks.append(f'<h3>{esc(L["session"])}</h3><ul><li><a href="{esc(pk["session"]["package_path"])}">'
                      f'{esc(pk["session"]["package_path"])}</a></li></ul>')
    if not blocks:
        return ""
    return (f'<section class="appendix" id="package" aria-labelledby="package-h">'
            f'<h2 id="package-h">{esc(L["package"])}</h2>' + "".join(blocks) + "</section>")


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


def write_transcript_html(turns, path, record, attached):
    lang = record["language"]
    L = UI[lang]
    ctx, parts = {"flat": True}, []
    for i, t in enumerate(turns):
        who = esc(speaker(t))
        ts = f' · <span class="muted">{esc(t["ts"])}</span>' if t.get("ts") else ""
        if t.get("models"):
            ts += f' · <span class="muted">{esc(" + ".join(t["models"]))}</span>'
        body = md_html(t["text"], lang, ctx) if t["text"] else f'<p class="muted"><em>{esc(placeholder(t))}</em></p>'
        if attached.get(i):
            body += '<p class="tools">Attached: ' + ", ".join(f'<a href="{esc(p)}">{esc(p)}</a>' for p in attached[i]) + "</p>"
        tools = f'<p class="tools">Tools: {esc(", ".join(t["tools"]))}</p>' if t["tools"] else ""
        parts.append(f'<article class="turn {t["role"]}" id="t{i}" dir="auto" aria-labelledby="t{i}-h">'
                     f'<h2 id="t{i}-h">[{i}] {who}{ts}</h2>{body}{tools}</article>')
    doc = f"""<!doctype html>
<html lang="{lang}" dir="{'rtl' if lang == 'he' else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(record['title'])} — {esc(L['transcript'])}</title>
<style>{CSS}</style>
</head>
<body>
<div class="page">
<header class="doc">
<p class="kicker">InSites · {esc(L['transcript'])}</p>
<h1>{esc(record['title'])}</h1>
<p class="meta">{len(turns)} {L['turns']} · <a href="index.html">{esc(L['back'])}</a> · <a href="transcript.md">transcript.md</a></p>
</header>
<main>
{chr(10).join(parts)}
</main>
<footer class="doc"><p>{L['prov']} · sha256 {record['sha256'][:12]}…</p></footer>
</div>
</body>
</html>
"""
    open(path, "w", encoding="utf-8").write(doc)


def plugin_version():
    here = os.path.dirname(os.path.abspath(__file__))
    for up in ("..", os.path.join("..", ".."), os.path.join("..", "..", "..")):
        f = os.path.join(here, up, ".claude-plugin", "plugin.json")
        try:
            return json.load(open(f, encoding="utf-8")).get("version")
        except Exception:
            continue
    return None


def sha_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


SESSION_DROP = {"prompt_snapshot", "cowork_memory_context"}  # the system prompt and the user's memory


def session_copy(path, tmp):
    """The session file line for line, without the rows that hold the system prompt or memory.
    Such a row is either of that type or, as in claude.ai session files, an attachment of that type."""
    kept, dropped = [], {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                o = json.loads(line)
                a = o.get("attachment")
                kind = a.get("type") if o.get("type") == "attachment" and isinstance(a, dict) else o.get("type")
            except Exception:
                kind = None
            if kind in SESSION_DROP:
                dropped[kind] = dropped.get(kind, 0) + 1
                continue
            kept.append(line)
    out = os.path.join(tmp, "session.jsonl")
    with open(out, "w", encoding="utf-8", newline="") as f:
        f.write("".join(kept))
    return out, len(kept), dropped


MAX_FILE = 300 * 1024 * 1024
EXT = {"image/png": ".png", "image/jpeg": ".jpg", "image/gif": ".gif", "image/webp": ".webp", "application/pdf": ".pdf"}


def collect_package(data, tmp):
    """Decide which files go into the package, under which name. Nothing is changed in them."""
    used, pk = set(), {"sources": [], "artifacts": [], "files": [], "images": [], "agents": [], "visual_pages": {}}
    copies = []  # (source path on disk, path in the package)

    def place(folder, src, turn, **extra):
        name = os.path.basename(src) or "file"
        entry = {"name": name, "turn": turn, "path": src, **extra}
        if os.path.isfile(src) and os.path.getsize(src) <= MAX_FILE:
            target = f"{folder}/{name}"
            n = 2
            while target in used:
                stem, ext = os.path.splitext(name)
                target = f"{folder}/{stem}-{n}{ext}"
                n += 1
            used.add(target)
            entry.update(package_path=target, bytes=os.path.getsize(src), sha256=sha_of(src))
            copies.append((src, target))
        else:
            entry.update(package_path=None)
        pk[folder].append(entry)
        return entry

    for src, info in sorted(data["sources"].items(), key=lambda x: x[1]["turn"]):
        place("sources", src, info["turn"], how=info["how"])
    for k, b in enumerate(data["blobs"]):
        ext = EXT.get(b.get("media_type"), "")
        f = os.path.join(tmp, f"message{b['turn']}-{b['kind']}{k + 1}{ext}")
        try:
            open(f, "wb").write(base64.b64decode(b["data"]))
            place("sources", f, b["turn"], how="pasted into the conversation", media_type=b.get("media_type"))
        except Exception:
            pass
    in_sources = {e["path"] for e in pk["sources"]}
    for src, pub in sorted(data["published"].items(), key=lambda x: x[1]["turn"]):
        m = re.search(r"https://claude\.ai/[^\s\"'<>)\]]*artifact/[^\s\"'<>)\]]+", data["results"].get(pub.get("id")) or "")
        place("artifacts", src, pub["turn"], url=m.group(0) if m else None)
    published = set(data["published"])
    own = data["export_outputs"]  # what an earlier export wrote: not a file of the session
    for src, turn in sorted(data["sent"].items(), key=lambda x: x[1]):
        if src not in published and os.path.basename(src) not in own:
            place("files", src, turn, how="sent")
    for src, turn in sorted(data["written"].items(), key=lambda x: x[1]):
        if (src not in published and src not in data["sent"] and src not in in_sources and src not in data["images"]
                and os.path.basename(src) not in own):
            place("files", src, turn, how="written")
    for src, turn in sorted(data["images"].items(), key=lambda x: x[1]):
        if src not in in_sources:
            place("images", src, turn)
    for k, a in enumerate(data["agents"], 1):
        f = os.path.join(tmp, f"agent-{k:02d}-message{a['turn']}.md")
        head = [f"# Agent report {k}", "", f"- message: {a['turn']}", f"- via: {a['via']}"]
        head += [f"- id: {a['id']}"] if a.get("id") else []
        head += [f"- summary: {a['summary']}"] if a.get("summary") else []
        head += ["", "The lines above are written by the export script. Everything below the rule is the report, "
                 "copied verbatim from the session file.", "", "---", ""]
        open(f, "w", encoding="utf-8").write("\n".join(head) + a["text"] + "\n")
        place("agents", f, a["turn"], via=a["via"], id=a.get("id"), summary=a.get("summary"), chars=len(a["text"]))["path"] = None
    return pk, copies


def after_assessment(turns, sections):
    if not sections:
        return []
    last = max(s["turn"] for s in sections)
    out = []
    for i, t in enumerate(turns):
        if i <= last or t["role"] != "assistant":
            continue
        heads = [re.sub(r"[*_`]", "", h).strip() for h in re.findall(r"^#{1,3}\s+(.+)$", t["text"], re.M)]
        if heads:
            out.append({"turn": i, "headings": heads[:3]})
    return out


# How each derived field was obtained. DATA.md defines the four labels.
FIELD_BASIS = {
    "messages.text (transcript)": "copied", "messages.row_ids": "copied", "messages.ts": "copied", "messages.models": "copied",
    "messages.author": "rule", "messages.kind": "rule", "messages.command": "copied", "messages.export_request": "rule",
    "messages.in_export": "position", "messages.stage_context": "position", "messages.after_assessment": "position",
    "stages.text": "copied", "stages.updates": "rule", "stage_versions.printed_in": "copied",
    "stage_versions.role": "rule", "stage_versions.partial": "heuristic", "stage_versions.preceded_by_user": "position",
    "later_revisions": "heuristic", "title": "rule", "package.sources.how": "rule", "visuals": "copied",
    "package.agents": "copied", "after_assessment": "position",
}


def prev_person(turns, idx):
    """The nearest message before idx that the person wrote. Order only: it says nothing about cause."""
    return next((j for j in range(idx - 1, -1, -1) if turns[j].get("author") == "person"), None)


def uid(conv, t):
    return f"{conv}:{t['row_ids'][0]}" if conv and t.get("row_ids") else None


def messages_table(turns, conv, sections, attached):
    last = max((s["turn"] for s in sections), default=None)
    printed = {}
    for s in sections:
        printed.setdefault(s["turn"], []).append(s["stage"])
    out, stage_ctx, exporting = [], None, False
    for i, t in enumerate(turns):
        if t.get("author") == "person":
            exporting = bool(t.get("export_request"))
        if i in printed:
            stage_ctx = max(printed[i])
        out.append({"n": i, "message_uid": uid(conv, t), "row_ids": t["row_ids"], "role": t["role"],
                    "author": t.get("author"), "kind": t.get("kind"), "ts": t.get("ts"), "ts_last": t.get("ts_last"),
                    "session_id": t.get("session_id"), "models": t.get("models") or [], "chars": len(t["text"]),
                    "command": t.get("command"), "export_request": bool(t.get("export_request")),
                    "in_export": exporting and t.get("author") != "person",
                    "after_assessment": last is not None and i > last, "stage_context": stage_ctx,
                    "attachments": attached.get(i, [])})
    return out


def stage_versions_table(turns, conv, sections):
    out = []
    for s in sections:
        p = prev_person(turns, s["turn"])
        out.append({"section": s["id"], "stage": s["stage"], "heading": s["heading"],
                    "printed_in": {"n": s["turn"], "message_uid": uid(conv, turns[s["turn"]])},
                    "partial": s["partial"], "role": s.get("role"), "chars": len(s["text"]),
                    "preceded_by_user": None if p is None else {
                        "n": p, "message_uid": uid(conv, turns[p]), "kind": turns[p].get("kind"),
                        "relation": "nearest_preceding_user_message", "basis": "position"}})
    return out


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--session")
    ap.add_argument("--name")
    ap.add_argument("--out", default="insites-export")
    ap.add_argument("--include-session", action="store_true",
                    help="also package the session file itself, without its system-prompt and memory rows")
    a = ap.parse_args()

    path = find_session(a.session)
    raw = open(path, "rb").read()
    rows, bad = load(path)
    warnings = [f"{bad} unreadable line(s) in the session file."] if bad else []
    turns, data, ai_title, run = walk(rows, warnings)
    run["plugin_version"] = plugin_version()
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
                warnings.append(f"Section {s['id']} was reprinted in part (message{'s' if len(s['updates']) > 1 else ''} "
                                f"{', '.join(str(u['turn']) for u in s['updates'])}); the record shows the text of message {s['turn']} "
                                "followed by each partial reprint, not a merged version.")
    revisions = later_revisions(turns, sections)
    for n in sorted(revisions):
        t = revisions[n]
        warnings.append(f"Stage {n} may have been revised after it was printed, in message{'s' if len(t) > 1 else ''} "
                        f"{', '.join(map(str, t))}; the record shows it as printed. Check the transcript.")

    name = a.name or f"insites-{datetime.date.today().isoformat()}-{os.path.basename(path)[:8]}"
    os.makedirs(a.out, exist_ok=True)
    tmp = os.path.join(a.out, f".{name}-pasted")
    os.makedirs(tmp, exist_ok=True)
    package, copies = collect_package(data, tmp)
    for key, v in visuals.items():
        origin = (v.get("origin") or "") if isinstance(v, dict) else ""
        if origin.startswith("published file "):
            fname = origin[len("published file "):]
            hit = next((e["package_path"] for e in package["artifacts"] if e["name"] == fname and e.get("package_path")), None)
            if hit:
                package["visual_pages"][key] = hit
    lost = [e["name"] for k in ("sources", "artifacts", "files", "images") for e in package[k] if not e.get("package_path")]
    if lost:
        warnings.append(f"{len(lost)} file(s) named in the conversation were no longer in the workspace and are listed but not packaged: "
                        + ", ".join(lost[:8]) + ("…" if len(lost) > 8 else "") + ".")
    if a.include_session:
        f, kept, dropped = session_copy(path, tmp)
        copies.append((f, "session/session.jsonl"))
        package["session"] = {"package_path": "session/session.jsonl", "rows_kept": kept, "rows_removed": dropped}
    here_dir = os.path.dirname(os.path.abspath(__file__))
    if os.path.isfile(os.path.join(here_dir, "DATA.md")):
        copies.append((os.path.join(here_dir, "DATA.md"), "DATA.md"))
        package["data_dictionary"] = "DATA.md"
    else:
        warnings.append("DATA.md, the description of the package's fields, was not found next to the script and is not in the package.")

    rc = data["row_counts"]
    empty = {}
    for t in turns:
        if t["role"] == "user" and not t["text"].strip():
            empty[t["kind"]] = empty.get(t["kind"], 0) + 1
    if empty:
        warnings.append(f"{sum(empty.values())} user message(s) have no text after cleaning ("
                        + ", ".join(f"{k} {v}" for k, v in sorted(empty.items()))
                        + "); each is kept as a message of its own, with a fixed label in the transcript.")

    conv = (run["session_ids"] or [None])[0]
    attached = {}
    for e in package["sources"]:
        if e.get("turn") is not None and e["turn"] < len(turns) and turns[e["turn"]]["role"] == "user":
            attached.setdefault(e["turn"], []).append(e.get("package_path") or e["name"])
    for k in stages:
        for s in stages[k]:
            s["after_user"] = prev_person(turns, s["turn"])
            for u in s["updates"]:
                u["after_user"] = prev_person(turns, u["turn"])

    stage_text = " ".join(s["text"] for v in stages.values() for s in v)
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    sha = hashlib.sha256(raw).hexdigest()
    title, title_source = pick_title(visuals, stages, ai_title)
    tools = {}
    for turn, calls in sorted(data["log"].items()):
        for c in calls:
            url = re.search(r"https://claude\.ai/\S+", data["results"].get(c["id"]) or "") if c["tool"] == "Artifact" else None
            tools.setdefault(str(turn), []).append({"tool": c["tool"], "input": c["input"], **({"url": url.group(0).rstrip(".,)")} if url else {})})
    record = {
        "schema": SCHEMA, "exported_at": now, "session_file": path, "sha256": sha,
        "title": title, "title_source": title_source, "conversation_title": ai_title,
        "language": lang_of(stage_text or " ".join(t["text"] for t in turns)),
        "run": run, "conversation_id": conv, "turn_count": len(turns),
        "turn_models": {str(i): t["models"] for i, t in enumerate(turns) if t.get("models")},
        "messages": messages_table(turns, conv, sections, attached),
        "stages_found": sorted(stages, key=int),
        "stages": stages, "stage_versions": stage_versions_table(turns, conv, sections),
        "later_revisions": {str(n): v for n, v in revisions.items()},
        "visuals": visuals, "after_assessment": after_assessment(turns, sections),
        "package": package, "tools": tools, "field_basis": FIELD_BASIS,
        "diagnostics": {"row_counts": data["row_counts"], "user_rows_empty_after_cleaning": data["diagnostics"],
                        "user_rows_skipped": data["skipped"]},
        "warnings": warnings,
    }

    folder = os.path.join(a.out, name)
    os.makedirs(folder, exist_ok=True)
    meta = {"title": title, "exported_at": now, "session_file": path, "sha256": sha, "attached": attached}
    write_transcript(turns, os.path.join(folder, "transcript.md"), meta)
    write_transcript_html(turns, os.path.join(folder, "transcript.html"), record, attached)
    json.dump(record, open(os.path.join(folder, "record.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    write_html(record, os.path.join(folder, "index.html"))
    zpath = os.path.join(a.out, f"{name}.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in ("index.html", "transcript.html", "transcript.md", "record.json"):
            z.write(os.path.join(folder, f), f"{name}/{f}")
        for src, target in copies:
            z.write(src, f"{name}/{target}")
    preview = os.path.join(a.out, f"{name}-record.html")
    shutil.copyfile(os.path.join(folder, "index.html"), preview)
    shutil.rmtree(tmp, ignore_errors=True)

    print(f"session file : {path} ({len(raw):,} bytes, {len(rows)} records)")
    print(f"run          : model {', '.join(run['models']) or (run['model_identity'] or {}).get('modelId') or 'unknown'}; "
          f"plugin {run['plugin_version'] or 'unknown'}")
    print(f"messages     : {len(turns)}  (user {sum(t['role'] == 'user' for t in turns)}, assistant {sum(t['role'] == 'assistant' for t in turns)})")
    skip = {k[len("user rows skipped: "):]: v for k, v in rc.items() if k.startswith("user rows skipped: ")}
    print(f"user rows    : {rc.get('user rows', 0) - rc.get('user rows: tool results only', 0)} as messages, "
          f"{rc.get('user rows: tool results only', 0)} tool results only, {sum(skip.values())} left out"
          + (" (" + ", ".join(f"{k} {v}" for k, v in sorted(skip.items())) + ")" if skip else ""))
    print(f"title        : {title} (from the {title_source})")
    print(f"stages found : {', '.join(record['stages_found']) or 'none'}")
    for n in record["stages_found"]:
        print(f"   stage {n}: " + "; ".join(
            f"{s['id']} (message {s['turn']}" + (f", then partial reprints in {', '.join(str(u['turn']) for u in s['updates'])}" if s["updates"] else "") + ")"
            for s in stages[n]))
    vis = [f"{k} from message {v['from_turn']} ({v['origin']})" if v.get("data") is not None else f"{k}: unparsed only"
           for k, v in visuals.items() if isinstance(v, dict)]
    print("visuals      : " + (", ".join(vis) or "none"))
    print("package      : " + ", ".join(f"{k} {sum(1 for e in package[k] if e.get('package_path'))}/{len(package[k])}"
                                       for k in ("sources", "artifacts", "files", "images", "agents"))
          + (", session file" if package.get("session") else ""))
    print("warnings     :" + ("" if warnings else " none"))
    for w in warnings:
        print("   - " + w)
    print(f"wrote        : {os.path.abspath(zpath)}  ({os.path.getsize(zpath):,} bytes)")
    print(f"wrote        : {os.path.abspath(preview)}  (the stage record, to view on its own)")


if __name__ == "__main__":
    main()
