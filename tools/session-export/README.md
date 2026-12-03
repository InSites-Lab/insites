# Session export

Saves an *InSites* assessment session as one package the user keeps. In the Claude plugin it is the `export` skill: say **export** (Hebrew: **ייצא תיעוד**) after any stage or at the end.

It writes `<name>.zip`, and a copy of the stage record to view on its own:

| In the package | Holds |
| --- | --- |
| `index.html` | The stages as printed, to read or print to PDF: contents, one section per stage, readable tables, English or Hebrew (right to left). Under each section, the message it was printed in and the user's message before it, both linked into the transcript. Links to everything below |
| `transcript.html` | The whole conversation, one anchor per message; each heading says who wrote the message (user, Claude or system), its kind when it is not plain text (a command, an answer, an attachment, a notification) and the model of each reply |
| `transcript.md` | The same, as plain text for processing. Tool calls are listed by name, under the reply that made them |
| `record.json` | A table of messages (author, kind, time, model, stable id); every stage section (`0.0`, `1.1`, …) with each version printed in the conversation, and a table of those versions with the user's message before each; the messages that may have revised a stage later; the knowledge-graph and dashboard `DATA`; the run (models, plugin version, dates); every tool call per message, with its input shortened; what was produced after the assessment; the package listing with a checksum for each file; how each derived field was obtained; the export's warnings |
| `DATA.md` | What each file and field holds, for a reader or a program processing many packages |
| `sources/` | The files the user attached, and any image or document pasted into the conversation |
| `artifacts/` | The pages published as artifacts, as they stand in the workspace, with their claude.ai links in the record |
| `files/` | Files sent to the user, written by the model or put in the outputs folder, such as a Word export |
| `images/` | Images the model looked at, such as pages it extracted from a PDF |
| `agents/` | The reports agents returned in the conversation, such as the epistemic audit, each copied as returned |
| `session/` | Only with `--include-session`: the session file itself, without its system-prompt and memory rows |

## How it works

`insites_export.py` reads the session file that the conversation's workspace keeps, and copies from it. The model does not retype anything, so the files are not a model's rendering of the session.

- **Messages.** Every message the user sent is a message of its own in the transcript, including a slash command, an answer chosen in a question, and an image sent without text. Messages the system wrote in the user's place, such as a background agent reporting back, are labelled as the system's. Who wrote a message is read from the structure of the session file, never from its wording.
- **The user's message before a stage.** The record links each printed version of a stage to the nearest earlier message the user wrote. The link records order only, not cause; deciding which message changed what is left to the analysis.
- **Stages.** A stage section is a heading `## N.x` or `### N.x` in a reply, up to the next such heading or the status line. When a section is printed again in full, the latest printing is shown. When it is printed again only in part (its heading says so: "changed rows", "replace the closing passage"), the earlier full text stays and the partial reprint follows it, labelled with its message. The script never merges the two.
- **Wording around the stages.** The closing question, the notation key, "Expand:" offers and the Stage 5 menu are removed; the notation key appears once at the top of the record.
- **Later revisions.** InSites may revise a stage in a later message without printing it again. The script cannot apply such a revision; it names the messages where one may have happened, in a note on the stage and in the warnings. The test is a heuristic: it can miss a revision, for example one the user approved in their own words.
- **Graph and dashboard.** `DATA` is taken from the file that was published as the artifact, as it stands in the workspace, and otherwise rebuilt by replaying every write and edit of it. JavaScript object literals are read as data without running them. What cannot be read is kept as raw text, marked unparsed, never dropped. The pages in `artifacts/` load the `atar-runtime` package from the web, so they need a connection to draw the graph and the dashboard.
- **Files.** Files are copied as they are in the workspace at the time of export. A file that is no longer there is listed in the record, without a copy.
- **Sources.** A source is a file under the conversation's `uploads` or `attachments` folder, listed from the message where its path first appears. A path in a tool call that is a shell pattern, a variable or a folder is not a source.

## Limits

- It needs a session file. A conversation run with a workspace has one; where there is none, the skill says so and exports nothing.
- An assessment continued in a new conversation from a Resume Capsule is exported one conversation at a time.
- The package holds the attached sources. Third-party documents keep their own rights; share the package accordingly.
- The JSON is the record for later research use; merging revisions into a final text is that later processing, outside the plugin.
- A file whose name contains a space is cut at the space where the script finds it in the text of a message.

Standalone use: `python3 -I insites_export.py [--session PATH] [--name NAME] [--out DIR] [--include-session]`. Python 3 standard library only; `node` is used, when present, as a last resort for reading a `DATA` literal.
