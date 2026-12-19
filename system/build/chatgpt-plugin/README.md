# Adapt InSites Web 11.6 for ChatGPT

[Download and install](../../chatgpt/README.md) · [Plugin metadata](plugin.json) · [Apache 2.0 license](../../../LICENSE)

The ZIP contains eight editable skills. **11.6** is the assessment specification. **0.1.12** is the ChatGPT package version. Imported copies need a new upload for updates.

## Start from the ZIP

Extract a copy into an empty folder. You can edit it without cloning this repository.

| Inside `insites-web/` | What to change |
| --- | --- |
| `plugin.json` | Set a new `name` and version. Under `extensions.com.openai.interface`, edit `displayName` and `defaultPrompt`. |
| `skills/<name>/SKILL.md` | Edit the description that helps ChatGPT select a task, then its instructions. |
| `skills/<name>/references/` | Keep the supporting files the skill reads. Some rules appear in several skills. |

For example, to change how an assessment starts, open `skills/assess/SKILL.md` and `skills/assess/references/stage-0.md`. For graphs and dashboards, see `browser.md` and `data-contract.md` under the relevant skill’s `references/`. The HTML loads `atar-runtime` 0.3.8 online. Keep the JSON escaping intact. Users copy questions from the view into the chat.

Rename the extracted folder to match the new plugin name, for example `my-plugin`. From its parent directory, use Python 3 to repackage it.

~~~sh
python -m zipfile -c my-plugin.zip my-plugin
python -m zipfile -t my-plugin.zip
~~~

Check that `my-plugin/plugin.json` is one level below the archive root. Import the ZIP in **ChatGPT → Plugins → Add ZIP file** where available. Select your copy by name in a new chat and test the change on a public document. Keep the license and applicable notices, and mark modified files before sharing.

## Rebuild InSites Web from source

For changes across skills, edit the [shared modules](../../modules/) or the Web templates here. [descriptions.json](descriptions.json) controls routing, [header.md](header.md) sets shared instructions, [browser.md](browser.md) supplies the HTML and [export.md](export.md) covers Markdown exports.

Run from the repository root with Python 3.10 or later.

~~~sh
python system/build/chatgpt-plugin/build.py
python system/build/chatgpt-plugin/build.py --check
~~~

The first command builds the [versioned ZIP](../../chatgpt/downloads/) in memory. The second checks every entry, skill names and stage texts without writing files. The repository build expects the original `insites-web` identifier.
