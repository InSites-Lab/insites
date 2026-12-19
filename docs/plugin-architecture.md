# InSites as a Claude plugin: how it is built

InSites is a **specification**: written instructions that a language model carries out stage by stage, with an expert review after each stage. The plugin is the same specification in different packaging. The stages, the stops, the epistemic marks and the session report are word for word the same as in the single-file edition. What changes is how the text is stored, loaded and delivered.

> **Development version.** It has been run on one assessment. It is not yet validated for formal assessments; use it at your own discretion.

## One source, built across platforms

```mermaid
flowchart LR
  M["system/modules/<br/>35 sections"] --> B["build.mjs<br/>joins and copies text"]
  B --> F["Single file<br/>for a Claude Project"]
  B --> P["Claude plugin<br/>8 skills + 1 agent"]
  B --> GM["Gemini Skill (self-contained SKILL.md / ZIP)<br/>+ single file for Gems"]
  P --> K["Marketplace<br/>InSites-Lab/insites"]
  K --> U["Your Claude account<br/>chat · Cowork · Claude Code"]
  M --> C["chatgpt-plugin build<br/>npm"]
  C --> G["ChatGPT Desktop plugin<br/>8 skills + MCP viewer"]
```

The specification is edited as modules, one per section. A build script joins them into the single file or splits them into the Claude plugin. The script only copies text and runs no code of its own, so what runs is still the specification. A check confirms that the joined modules equal the single file. The ChatGPT Desktop plugin has its own build, in [`system/chatgpt/plugin/`](../system/chatgpt/plugin/), which reads the same modules.

## Inside the plugin

| Part | What it holds | When it loads |
|---|---|---|
| `assess` skill | The core: role, governance, rules, notation. Stages 0–6 are stored as separate files | The core loads when an assessment starts and governs every turn after that. Each stage file is read when that stage begins, never ahead of it |
| Reference files | Value, context and change vocabularies; the Hebrew overlay; image analysis; the resume capsule | When a stage or the language calls for them |
| Product skills | `knowledge-graph`, `dashboard`, `read-assessment`, `read-collection`, `stage-spec`, `claim-extractor` | On their trigger (`kg`, `dashboard`, …). The core rules keep applying |
| `export` skill | A short instruction and a bundled Python script that copies the session out of the conversation's session file into one package: the stages as printed, the transcript, the graph and dashboard data, and copies of the sources, artifacts and files of the session. The only part of the plugin that runs code. See [`tools/session-export/`](../tools/session-export/) | On request (`export`, `ייצא תיעוד`) |
| `epistemic-auditor` agent | Checks a stage's marks against the sources in a separate, clean context. It flags and never rewrites | Only on request, and only in Cowork and Claude Code. In chat, `assess` re-checks itself and says so |

The knowledge graph and the dashboards are drawn by `atar-runtime`, a pinned package loaded from a CDN. This is the same in every edition.

## How it differs from the other editions

| Edition | What you load | What is in context | How a new version reaches you |
|---|---|---|---|
| **Claude Project** (single file) | One file pasted into the Project's instructions | The whole specification, every turn | A new file, replaced by hand in each Project |
| **Claude plugin** | Installed once to your account from the marketplace | The core, plus the stage or product currently in use | A version bump in the repository; installed copies pick it up through **Check for updates** |
| **Gemini Skill** | A self-contained `SKILL.md` (or ZIP) uploaded once under **Customize → Skills** (`insites`); a development version | The full Gemini-adapted specification in one `SKILL.md` (avoids Gemini Web's `missing_files` bug on external `references/`) | Re-upload `SKILL.md` or the ZIP |
| **Gemini Gem** (single file) | One file pasted into a Gem's instructions | The whole specification | Replaced by hand |
| **Custom GPT** | `instructions.md` plus eight knowledge files, split because of the instruction field's size limit | The instructions, with the rest consulted as knowledge | Files re-uploaded by hand |
| **ChatGPT Desktop plugin** | A ZIP imported once with Plugin Creator in a personal account; a development version | Eight skills, each loaded on its task, and an MCP viewer for the knowledge graph and dashboards | A new ZIP, imported by hand |

The two Claude editions, the two Gemini v11.6 editions and the ChatGPT Desktop plugin are built from the modules. The Custom GPT files are maintained as a separate port; the modules are kept platform-neutral so that they can later be built from the same source too.

The editions are ports of one architecture to different platforms. **They have not been compared, and nothing here claims that one runs an assessment better than another.**

## For a demo

- Install: **Customize → Plugins → Add → Add marketplace → `InSites-Lab/insites`**, then add **insites**.
- Start: upload the site documentation and say **begin assessment** (Hebrew: **התחל הערכה**). If it does not start, choose **assess** from the `/` menu.
- Use the plugin **or** the single file in a Project's instructions, never both. Two copies of the core rules in one conversation can disagree.
