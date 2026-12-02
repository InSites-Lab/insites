# Session export

Saves an *InSites* assessment session as files the user keeps. In the Claude plugin it is the `export` skill: say **export** (Hebrew: **ייצא תיעוד**) after any stage or at the end.

It writes three files:

| File | Holds |
| --- | --- |
| `<name>-transcript.md` | The whole conversation, turn by turn. Tool calls are listed by name only |
| `<name>-record.json` | The final text of every stage section (`0.0`, `1.1`, …), with the turns of its earlier versions; the knowledge-graph and dashboard `DATA`, if they were built; the export's warnings |
| `<name>-record.html` | The same stages, to read or print to PDF |

## How it works

`insites_export.py` reads the session file that the conversation's workspace keeps, and copies from it. The model does not retype anything, so the files are not a model's rendering of the session.

- A stage section is a heading `## N.x` in an assistant turn, up to the next such heading or the status line. When a section appears more than once, the last one is exported and the earlier turns are listed.
- Graph and dashboard data are rebuilt by replaying every write and edit of the artifact file, so later corrections are included.
- What the script cannot copy with confidence becomes a warning, never a guess. The main one: a turn that changes an earlier stage without printing it again. The skill then offers to print that stage in full and export again.

## Limits

- It needs a session file. A conversation run with a workspace has one; where there is none, the skill says so and exports nothing.
- The JSON is the record for later research use; that processing is outside the plugin.

Standalone use: `python3 -I insites_export.py [--session PATH] [--name NAME] [--out DIR]`. Python 3 only; `markdown` and `node` are used when present.
