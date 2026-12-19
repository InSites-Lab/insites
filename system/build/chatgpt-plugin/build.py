"""Build InSites Web from the shared specification. Python 3.10+, standard library."""
import argparse
import io
import json
import re
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SYSTEM = HERE.parents[1]
CLAUDE = HERE.parent / "claude-plugin"
DEST = SYSTEM / "chatgpt"
VIEWS = {"knowledge-graph": "kg", "dashboard": "assessment", "read-collection": "collection"}


def read(path):
    return path.read_text(encoding="utf-8")


def sub(text, pattern, value):
    result, count = re.subn(pattern, lambda match: value, text, flags=re.M)
    if count != 1:
        raise ValueError(f"Expected one match for {pattern}, got {count}")
    return result


def adapt(key, text):
    """Replace host-specific instructions while retaining the shared analytical text."""
    text = re.sub(r'> \*\*Cross-platform reference\*\*:.*',
                  '> **Visual reference**: Visual tokens and entity categories are documented in the bundled runtime contract.', text)
    if key == "00-core-system":
        text = text.replace("## System Prompt:", "## System Specification:")
        text = text.replace("**React artifacts**", "**interactive HTML views**")
        text = sub(text, r"\*\*Artifact JS safety.*", "**Visual safety**: Use only the supplied browser template and approved, escaped JSON. No custom HTML tabs. Questions are copied manually into chat.")
        text = text.replace("artifact", "visual product").replace("Artifact", "Visual product")
    if key == "01-spec-command":
        text = text.replace("Create it as an editable Markdown document artifact. After the user edits it, offer to download the artifact's current version.",
                            "Deliver editable Markdown text, and a downloadable Markdown file when file creation is available. After a revision, offer the revised file.")
    if key == "30-continuity":
        text = sub(text, r"### Heavy-turn pre-flight[\s\S]*", "### Visual-product pre-flight\n\nBefore a graph or dashboard, offer a Resume Capsule first if the user wishes to save progress. Do not claim access to the remaining quota or propose model-specific usage estimates. Skip the offer if the user already asked to generate the product immediately.\n")
    if key == "41-ca-kg":
        text = sub(text, r"> \*\*Platform note.*", "> **Rendering**: After approval, use the interactive HTML in `references/browser.md`.")
        text = sub(text, r"### 1\. Trigger and Artifact Enforcement[\s\S]*?(?=### 2\.)",
                   "### 1. Trigger and Rendering Enforcement\n\n- Execute only on an explicit Knowledge Graph request.\n- Use the exact browser template with the approved DATA.\n- Do not generate an alternative renderer or one-off model call.\n\n")
        text = sub(text, r"Place the projected graph.*", "Put the approved nodes and edges in DATA with type \"kg\". The runtime detects RTL.")
        text = sub(text, r"4\. \*\*Output\*\*: the §4 shell only.*", "4. **Output**: Follow `references/browser.md` for Preview and file delivery.")
    if key == "42-ca-db-f":
        text = sub(text, r"### Rendering[\s\S]*", "### Interactive browser output\n\nUse `references/browser.md` and `references/data-contract.md`. Only the pinned atar-runtime 0.3.8 renders the approved DATA. Use structured tabs only. " + MANUAL + "\n")
    if key in ("43-ca-db", "53-ca-db-c"):
        text = sub(text, r"- \*\*Format\*\*:.*", "- **Format**: Follow `references/browser.md` for Preview and file delivery.")
        text = sub(text, r"1\. \*\*Output\*\*:.*", "1. **Output**: Follow `references/browser.md` for Preview and file delivery.")
        text = re.sub(r"a live \*\*AI Query\*\* tab.*", "an **AI Query** tab that prepares a question for manual copying into the conversation.", text)
    if key in ("41-ca-kg", "43-ca-db", "53-ca-db-c"):
        section = 3 if key == "53-ca-db-c" else 4
        kind = {"41-ca-kg": "kg", "43-ca-db": "assessment", "53-ca-db-c": "collection"}[key]
        text = sub(text, rf"### {section}\. Artifact[\s\S]*?(?=### {section+1}\.)",
                   f'### {section}. Interactive browser output\n\nRead `references/browser.md` now and follow its full HTML template with DATA.type = "{kind}". Read `references/data-contract.md` before assembling data.\n\n')
        text = text.replace("Respond **only** with the artifact (no surrounding prose).", "Call the rendering tool; no surrounding prose on success. Explain failures in chat.")
    if key == "51-ma-ra":
        text = text.replace("generate Timeline artifact.", "offer a timeline view through the assessment dashboard, preserving the approved events; generate only on acceptance.")
    if key == "52-ma-rc":
        text = sub(text, r"\*\*What it is\*\*:.*", "**What it is**: when code execution is available, parse the uploaded tabular file and compute exact counts. On request, create a downloadable workbook when supported; otherwise provide CSV or structured JSON. If execution is unavailable, state that the figures were not computed and do not present estimates as verified counts.")
    return (text.replace("GPT/Claude key aliases", "supported key aliases")
            .replace("in-prompt", "in the specification").replace("in this prompt", "in this specification")
            .replace("live **AI Query**", "copy-mode **AI Query**")
            .replace(" · `custom` (`{html}`)", "").replace(", `custom` (raw HTML)", ""))


def contract():
    text = read(SYSTEM / "atar-runtime/data-contract.md")
    text = sub(text, r"^\*\*0\.3\.8 is.*", "**Bundled runtime: 0.3.8.**")
    text = sub(text, r"^The bot emits.*", "The assistant sends one approved DATA object with a type discriminator. The HTML template mounts the pinned browser runtime. Field aliases are supported by normalize().")
    text = text.replace("### Assessment / Collection back-compat aliases (GPT abbreviated ↔ Claude full)", "### Assessment / Collection field aliases")
    text = text.replace("| canonical (Claude) | also accepted (GPT) |", "| canonical field | accepted alias |")
    text = text.replace("Custom HTML tabs remain supported by the runtime; the current DeepSeek shell deliberately accepts only structured tabs.", "This edition allows only structured tabs. Never include a custom tab.")
    text = text.replace(" · `custom` (`{html}`)", "").replace(", `custom` (raw HTML)", "")
    text = text.replace("live **AI Query**", "copy-mode **AI Query**")
    return sub(text, r"## host[\s\S]*", "## Conversation delivery\n\n" + MANUAL + "\n")


def extractor(source):
    text = sub(source, r"^\*\*Default transcript\*\*:.*", "**Default transcript**: the CBSA transcript explicitly supplied by the user. No bundled transcript is assumed.")
    text = text.replace("Extraction agent: Claude Code claim-extractor v1.1", "Extraction protocol: InSites claim-extractor codebook v1.1")
    text = sub(text, r"^Save the full report alongside.*", "Offer the full report as `claim-extraction-[date].md` in the user-selected output location.")
    return sub(text, r"- v1\.0:.*", "")


MANUAL = "The AI Query panel uses copy mode. The user pastes the question into the current chat and names the selected item if needed. Answer from the approved record without advancing the stage. No automatic delivery."


def assemble():
    spec = json.loads(read(SYSTEM / "modules/manifest.json"))
    config = json.loads(read(CLAUDE / "skills.json"))
    skills = config["skills"]
    sources = {m["id"]: SYSTEM / "modules" / m["file"] for m in spec["modules"]}

    def join(ids):
        return "\n\n".join(adapt(key, read(sources[key])) for key in ids)

    files = {"plugin.json": read(HERE / "plugin.json"), "README.md": read(HERE / "README.plugin.md")}
    files["LICENSE"] = read(SYSTEM.parent / "LICENSE")
    data = contract()
    for name, skill in skills.items():
        root = f"skills/{name}/"
        entry = root + "SKILL.md"
        if name == "export":
            files[entry] = read(HERE / "export.md")
            continue
        if name == "claim-extractor":
            files[entry] = extractor(read(SYSTEM.parent / skill["copy"]))
            continue
        refs = dict(skill["references"], **{"core-rules.md": skills["assess"]["body"]})
        if name == "assess":
            refs["entity-categories.md"] = ["29-ca-ec"]
        if name == "read-assessment":
            refs["session-report.md"] = ["17-session-report"]
        if name == "read-collection":
            refs["notation.md"] = ["03-notation"]
        header = read(HERE / "header.md").replace("__NAME__", name) + "\n"
        header = header.replace("__DESCRIPTION__", json.dumps(DESCRIPTIONS[name], ensure_ascii=False))
        if name == "assess":
            header += read(HERE / "assessment.md") + "\n"
        if name in VIEWS:
            header += "For visual output, first read `references/browser.md`. It governs delivery, including Preview and HTML download. " + MANUAL + "\n\n"
            files[root + "references/browser.md"] = read(HERE / "browser.md").replace("__KIND__", VIEWS[name])
        header += "Read supporting files on demand:\n"
        for leaf, ref in refs.items():
            ids = ref if isinstance(ref, list) else ref["modules"]
            suffix = "; read only for the requested stage" if leaf.startswith("stage-") else ""
            header += f"- `references/{leaf}`: {', '.join(ids)}{suffix}\n"
            body = join(ids)
            if isinstance(ref, dict) and "footer" in ref:
                body += read(CLAUDE / config["footers"][ref["footer"]])
            files[root + "references/" + leaf] = body
        files[root + "references/data-contract.md"] = data
        files[entry] = header + "- `references/data-contract.md`: display data field shapes\n\n" + join(skill["body"])
    return spec["version"], files


DESCRIPTIONS = json.loads(read(HERE / "descriptions.json"))


def validate(version, files):
    claude = SYSTEM / "claude/plugin/skills"
    names = {path.split("/")[1] for path in files if path.endswith("/SKILL.md")}
    if names != {p.parent.name for p in claude.glob("*/SKILL.md")}:
        raise ValueError("Claude and Web skill sets differ")
    metadata = json.loads(files["plugin.json"])
    if metadata["name"] != "insites-web" or f"CBSA {version} " not in metadata["description"]:
        raise ValueError("Update the plugin metadata for the current specification")
    if f"version: v{version} " not in files["skills/assess/references/core-rules.md"]:
        raise ValueError("Specification version mismatch")
    for i in range(7):
        rel = f"assess/references/stage-{i}.md"
        if not read(claude / rel).endswith(files["skills/" + rel]):
            raise ValueError(f"Stage differs from Claude: {i}")
    for path, text in files.items():
        if any(token in text for token in ("render_insites", "insites_connection_test", "MCP App", "window.claude", "MCP server")):
            raise ValueError(f"Unsupported integration in {path}")
        if path.endswith("/SKILL.md"):
            for ref in re.findall(r"`(references/[\w-]+\.md)`", text):
                if (Path(path).parent / ref).as_posix() not in files:
                    raise ValueError(f"Missing {ref} for {path}")


def archive(files):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as z:
        for path, text in sorted(files.items()):
            item = zipfile.ZipInfo("insites-web/" + path, (2026, 12, 19, 0, 0, 0))
            item.external_attr = 0o100644 << 16
            item.create_system = 3
            z.writestr(item, text.encode("utf-8"), compress_type=zipfile.ZIP_DEFLATED)
    return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify published files without writing")
    args = parser.parse_args()
    version, files = assemble()
    validate(version, files)
    plugin = DEST / "plugin"
    extra = {p.relative_to(plugin).as_posix() for p in plugin.rglob("*") if p.is_file()} - files.keys()
    if extra:
        raise ValueError(f"Review unexpected files in {plugin}: {sorted(extra)}")
    downloads = DEST / "downloads"
    release = downloads / f"insites-web-{version}.zip"
    alias = downloads / "insites-chatgpt.zip"
    if not args.check:
        for path, text in files.items():
            output = plugin / path
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(text.encode("utf-8"))
        downloads.mkdir(parents=True, exist_ok=True)
        payload = archive(files)
        release.write_bytes(payload)
        alias.write_bytes(payload)
    if release.read_bytes() != alias.read_bytes():
        raise ValueError("The compatibility download differs from the release")
    with zipfile.ZipFile(release) as z:
        if sorted(z.namelist()) != sorted("insites-web/" + p for p in files):
            raise ValueError("Unexpected ZIP contents")
        for path, text in files.items():
            if not (text.encode("utf-8") == (plugin / path).read_bytes() == z.read("insites-web/" + path)):
                raise ValueError(f"Outdated plugin file or download: {path}")
    print(f"InSites Web {version}: {len(files)} files verified, both ZIPs match, Claude stages 0-6 match")


if __name__ == "__main__":
    main()
