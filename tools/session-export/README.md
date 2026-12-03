# Session export

Saves an *InSites* assessment session as one package the user keeps. In the Claude plugin it is the `export` skill: say **export** (Hebrew: **ייצא תיעוד**) after any stage or at the end.

It writes `<name>.zip`, and a copy of the stage record to view on its own:

| In the package | Holds |
| --- | --- |
| `index.html` | The stages as printed, to read or print to PDF: contents, one section per stage, readable tables, English or Hebrew (right to left). Links to everything below; turn numbers link into the transcript |
| `transcript.html` | The whole conversation, one anchor per turn; each reply is headed with the model that wrote it |
| `transcript.md` | The same, as plain text for processing. Tool calls are listed by name, under the reply that made them |
| `record.json` | Every stage section (`0.0`, `1.1`, …) with each version printed in the conversation; the turns that may have revised a stage later; the knowledge-graph and dashboard `DATA`; the run (models, plugin version, dates) and the model of each turn; every tool call per turn, with its input shortened; what was produced after the assessment; the package listing with a checksum for each file; the export's warnings |
| `sources/` | The files the user attached, and any image or document pasted into the conversation |
| `artifacts/` | The pages published as artifacts, as they stand in the workspace, with their claude.ai links in the record |
| `files/` | Files sent to the user in the conversation, such as a Word export |
| `images/` | Images the model looked at, such as pages it extracted from a PDF |

## How it works

`insites_export.py` reads the session file that the conversation's workspace keeps, and copies from it. The model does not retype anything, so the files are not a model's rendering of the session.

- **Stages.** A stage section is a heading `## N.x` or `### N.x` in an assistant turn, up to the next such heading or the status line. When a section is printed again in full, the latest printing is shown. When it is printed again only in part (its heading says so: "changed rows", "replace the closing passage"), the earlier full text stays and the partial reprint follows it, labelled with its turn. The script never merges the two.
- **Wording around the stages.** The closing question, the notation key, "Expand:" offers and the Stage 5 menu are removed; the notation key appears once at the top of the record.
- **Later revisions.** InSites may revise a stage in a later turn without printing it again. The script cannot apply such a revision; it names the turns where one may have happened, in a note on the stage and in the warnings. The test is a heuristic: it can miss a revision, for example one the user approved in their own words.
- **Graph and dashboard.** `DATA` is taken from the file that was published as the artifact, as it stands in the workspace, and otherwise rebuilt by replaying every write and edit of it. JavaScript object literals are read as data without running them. What cannot be read is kept as raw text, marked unparsed, never dropped. The pages in `artifacts/` load the `atar-runtime` package from the web, so they need a connection to draw the graph and the dashboard.
- **Files.** Files are copied as they are in the workspace at the time of export. A file that is no longer there is listed in the record, without a copy.
- **Sources.** A source is a file under the conversation's `uploads` or `attachments` folder, listed from the turn where its path first appears. A path in a tool call that is a shell pattern, a variable or a folder is not a source.

## Limits

- It needs a session file. A conversation run with a workspace has one; where there is none, the skill says so and exports nothing.
- An assessment continued in a new conversation from a Resume Capsule is exported one conversation at a time.
- The package holds the attached sources. Third-party documents keep their own rights; share the package accordingly.
- The JSON is the record for later research use; merging revisions into a final text is that later processing, outside the plugin.

Standalone use: `python3 -I insites_export.py [--session PATH] [--name NAME] [--out DIR]`. Python 3 standard library only; `node` is used, when present, as a last resort for reading a `DATA` literal.
