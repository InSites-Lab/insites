# Specification modules

This folder is the **source** of the *InSites* specification, held as one module per section. It is for anyone who edits or adapts the specification. To run an assessment you do not need it: use an edition from [`../claude/`](../claude/README.md), [`../chatgpt/`](../chatgpt/README.md) or the other platform folders.

[`manifest.json`](manifest.json) lists the modules in order. Joined in that order they are the single-file Claude edition, word for word.

## What is built from here

| Edition | Built by | Output |
|---|---|---|
| Claude, single file | `node system/build/build.mjs --monolith` | [`../claude/InSites-single-file.md`](../claude/InSites-single-file.md) |
| Claude plugin | `node system/build/build.mjs` | [`../claude/plugin/`](../claude/plugin/), with the wrappers in [`../build/claude-plugin/`](../build/claude-plugin/) |
| Gemini Skill | `node system/build/build.mjs --gemini` (or `--all`) | [`../gemini/insites-gemini-skill-v11.6.zip`](../gemini/insites-gemini-skill-v11.6.zip), with the adapters in [`../build/gemini-skill/`](../build/gemini-skill/) |
| InSites Web for ChatGPT | `python system/build/chatgpt-plugin/build.py` | [InSites Web ZIP](../chatgpt/downloads/) and [installation guide](../chatgpt/README.md) |

The modules are kept platform-neutral.

## How the modules are grouped

| Numbers | Content |
|---|---|
| 00–05 | Core: role, governance, rules, epistemic notation |
| 10–17 | Stages 0 to 6 and the session report |
| 20–31 | Reference material: vocabularies of values, contexts and change, the integrity model, image analysis, continuity, the Hebrew overlay |
| 40–43 | Knowledge graph and dashboards |
| 50–53 | Reading an assessment, reading a collection, the collection dashboard |

The `divider` modules and `99-end-marker.md` only structure the joined file.

## Editing

1. Edit the module, never a generated output.
2. Run `node system/build/build.mjs --check`. After a module changes it fails on purpose, because the modules no longer equal the single file named as `source` in the manifest.
3. Run `node system/build/build.mjs --monolith` to regenerate the single file at the stable `source` path. Run `node system/build/build.mjs --check` again to verify it. To write a separate copy, use `--monolith <path>`.
4. If the change alters behaviour, raise the plugin version in [`../build/claude-plugin/.claude-plugin/plugin.json`](../build/claude-plugin/.claude-plugin/plugin.json) and in the root `.claude-plugin/marketplace.json`.

The build only joins and copies text; nothing it produces runs as code. Licence: Apache-2.0, as for the rest of `system/`.
