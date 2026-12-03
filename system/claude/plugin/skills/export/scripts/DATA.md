# What this package holds

This package was produced by the InSites export script (`insites_export.py`) from the saved session file of one conversation. The script copies; it does not interpret the assessment, and the model wrote none of these files. This file describes the package and the fields of `record.json`, and is the same in every package of the same schema (`record.json` → `schema`).

## Files

| Path | What it is |
|---|---|
| `index.html` | The stage record: every stage as printed, with the message it was printed in and the user's message before it |
| `transcript.html`, `transcript.md` | The whole conversation, one heading per message, numbered from 0 |
| `record.json` | Everything below, for processing |
| `DATA.md` | This file |
| `sources/` | Files the user attached or pasted |
| `artifacts/` | Pages published as artifacts, as they stood on disk at export |
| `files/` | Files the model sent to the user, wrote, or put in the outputs folder |
| `images/` | Images the model opened that are not among the sources |
| `agents/` | Reports returned by agents (subagents, background tasks), each verbatim under a short header the script writes |
| `session/session.jsonl` | Only when the export was run with `--include-session`: the session file line for line, without the rows, or attachment rows, of type `prompt_snapshot` and `cowork_memory_context` (the system prompt and the user's memory). Everything else stays, including the paths and identifiers the harness writes into ordinary rows |

## Messages

A message is one numbered heading in the transcript. Every row of the session file that the person sent is a message of its own, even when nothing is left of it after the system's tags are removed. Consecutive rows written by the model with no user row between them are one message.

**Author** (`messages[].author`), from the structure of the row, never from its content:

- `person`: the user typed or chose it.
- `model`: Claude wrote it.
- `system`: the harness wrote it in the user's place, e.g. a background agent's notification or a command's output.

**Kind** (`messages[].kind`):

- `text`: ordinary text.
- `command`: a slash command, shown as `/name args`.
- `answer`: the user's answer to a question the model asked with a tool.
- `attachment only`: an image or document with no text.
- `notification`: a background task reporting back (author `system`).
- `system output`: tags the harness wrote, such as a command's output; the text is not copied.
- `empty after cleaning`: nothing was left after the system's tags were removed; the row is described in `diagnostics`.
- `tools only`: a reply that only called tools, before the next user message.

## Identifiers

- `conversation_id`: the first session id of the session file.
- `messages[].message_uid`: `conversation_id:row id`, the id of the message's first row in the session file. It is stable across exports of the same conversation; the message number `n` is not, because a later version of the script may split or join messages differently. **Cite a message by `message_uid`.**
- `messages[].row_ids`: every session-file row that makes up the message.

## Fields of `record.json`

| Field | Content |
|---|---|
| `schema`, `exported_at`, `session_file`, `sha256` | Which schema, when, from which file, and the file's checksum |
| `run` | The models, harness and plugin versions, session ids, first and last timestamps |
| `messages` | One row per message: `n`, `message_uid`, `row_ids`, `role`, `author`, `kind`, `ts`, `ts_last`, `session_id`, `models`, `chars`, `command`, `export_request`, `in_export`, `after_assessment`, `stage_context`, `attachments` |
| `turn_models` | The model(s) that wrote each reply, by message number |
| `stages` | By stage number: each section with its base text, partial updates, every printed version, and `after_user` |
| `stage_versions` | One row per printed version of a section: `section`, `stage`, `heading`, `printed_in`, `partial`, `role`, `chars`, `preceded_by_user` |
| `later_revisions` | Stages that may have been revised later without being printed again, with the messages to check |
| `visuals` | The knowledge-graph and dashboard data, from the last version that could be read |
| `after_assessment` | Headings of the replies after the last stage |
| `package` | Every file in the package, with the message it belongs to and how it got there (`how`) |
| `tools` | The tool calls of each message, with inputs cut to 300 characters |
| `field_basis` | How each derived field was obtained (below) |
| `diagnostics` | Row counts by type; every user row that was empty after cleaning; every user row left out of the transcript (a subagent's conversation, a row the harness marked as its own, a compaction summary). For each row: its time, id, tag names, block types and size, never its content |
| `warnings` | What the script could not copy faithfully |

Older field names keep the word `turn` for a message number.

**`stage_versions[].role`**: `base` is the version the stage record shows; `update` is a partial reprint shown after it; `superseded` is a full version printed before the base; `empty` has nothing left once the fixed wording is removed.

**`messages[].stage_context`**: the highest stage printed in this message or before it. **`in_export`**: a message after a request to export and before the user's next message. **`after_assessment`**: after the last message that printed a stage.

## The link between a stage and the user's message

`stage_versions[].preceded_by_user` names the nearest message before the version that the person wrote (`author: person`), with the relation `nearest_preceding_user_message`. **It records order, not cause.** That the version came after that message does not mean the message brought it about: a user's "continue" precedes almost every stage. Deciding which message changed what is analysis, done outside the export.

## How each field was obtained

| Label | Meaning |
|---|---|
| `copied` | Taken verbatim from the session file |
| `position` | Derived from the order of messages only |
| `rule` | Derived by a fixed rule on the structure of the rows (e.g. a row with command tags is a command) |
| `heuristic` | Derived by pattern matching on the text; may be wrong, and is reported for a reader to check |

`field_basis` in `record.json` gives the label of each field.

## Limits

- A file whose name contains a space is cut at the space when it is found in the text of a message.
- `later_revisions` and `partial` are found by wording; a revision phrased otherwise is missed.
- Files that were no longer on disk at export are listed in `package` without a `package_path`.
