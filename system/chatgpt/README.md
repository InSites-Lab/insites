# *InSites* for ChatGPT

## InSites Web 11.6

[Download InSites Web 11.6 (ZIP)](https://raw.githubusercontent.com/InSites-Lab/insites/main/system/chatgpt/downloads/insites-web-11.6.zip) · [Sample document in Hebrew](https://raw.githubusercontent.com/InSites-Lab/insites/main/sites-data/Ayelet-waterTower/Ayelet-WT.docx) · [Plugin files](marketplace/insites-web/)

This research preview uses eight skills and needs no MCP server. Use public sample material only. Choose one edition per conversation.

### Try it in ChatGPT on the web

1. Download the ZIP above. Keep it zipped.
2. In [ChatGPT Plugins](https://chatgpt.com/plugins), choose **Add ZIP file** if available. Select `insites-web-11.6.zip`, then install **InSites Web**. The [upload option depends on account and workspace permissions](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt). Imported copies need a new import for updates.
3. Start a new chat. Select **InSites Web** using @, attach a heritage document and send **Begin assessment. Stop after Stage 0.** Check the source inventory and missing information before continuing.
4. Once you have approved findings, request a knowledge graph or assessment dashboard. A collection dashboard needs a collection analysis. Open **Preview** when available or save the HTML and open it in a browser. The views load public libraries and may request map tiles. Copy questions from the view back to the chat.

### התקנה ב־ChatGPT

[להורדת התוסף](https://raw.githubusercontent.com/InSites-Lab/insites/main/system/chatgpt/downloads/insites-web-11.6.zip) · [מסמך לדוגמה על מגדל המים באיילת השחר](https://raw.githubusercontent.com/InSites-Lab/insites/main/sites-data/Ayelet-waterTower/Ayelet-WT.docx)

באתר ChatGPT פתחו את Plugins ובחרו **Add ZIP file** אם האפשרות זמינה בחשבון. העלו את הקובץ ללא חילוץ והתקינו את **InSites Web**. בשיחה חדשה בחרו את התוסף באמצעות @, צרפו את מסמך הדוגמה וכתבו **התחל הערכה בעברית. עצור אחרי שלב 0 וחכה לאישורי.** בדקו את רשימת המקורות ואת פערי התיעוד. לאחר אישור ממצאים אפשר לבקש גרף ידע או דשבורד.

### Install from the repository marketplace

For Codex CLI, use the [OpenAI catalog](../../.agents/plugins/marketplace.json).

```sh
codex plugin marketplace add InSites-Lab/insites
codex plugin add insites-web@insites-lab
```

Local installation in Codex does not establish availability in a browser chat. Workspace administrators can [import the marketplace from GitHub](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github). For Claude, use the [Claude installation guide](../claude/plugin/README.md).

## Other editions

### The Custom GPT

1. In ChatGPT, create a GPT and open its configuration.
2. Paste [`custom-gpt/en/instructions.md`](custom-gpt/en/instructions.md) into its instructions.
3. Upload the eight other files in [`custom-gpt/en/`](custom-gpt/en/) as its knowledge.
4. In a conversation with the GPT, upload a heritage document and say **start**. The GPT runs Stage 0, reports what the documentation lacks, and pauses for your review.

ChatGPT splits what the single-file editions carry together, because of the size limit of the instructions field. `instructions.md` holds the workflow; the rest are loaded as knowledge:

`cbsa-stages.md` the stage specifications · `cbsa-appendices.md` the reference vocabularies, the rules and other reference material · `kg-spec.md`, `dashboard-spec.md`, `collection-dashboard-spec.md`, `report-tab-spec.md` the rendered outputs · `ma-ra-spec.md`, `ma-rc-spec.md` the read-assessment and read-collection workflows.

**These are runtime inputs**, written to be loaded by the platform rather than read. Where the same mechanism is also explained for a reader, that explanation is in [`../../docs/`](../../docs/); the two serve different jobs and neither is a copy of the other.

A Hebrew workshop port is developed separately in [`custom-gpt/hebrew/`](custom-gpt/hebrew/). It does not replace or modify the English files, which remain canonical, and it remains a candidate until it passes ChatGPT Preview checks in both a builder and a participant account.

### The ChatGPT Desktop plugin with MCP

Follow the four steps in [`downloads/README.md`](downloads/README.md); the same instructions are inside the ZIP. The plugin carries eight skills and a connection to the *InSites* MCP server, which serves the viewer for the knowledge graph and the dashboards. That server is unauthenticated: do not send private assessment material.

### Desktop source and build

The separate desktop plugin's source is [`plugin/`](plugin/). It builds the eight skills from the same [modules](../modules/) as the Claude editions and includes the stateless MCP server and its viewer; its README gives the build and packaging steps. The Custom GPT files are maintained as a separate port.
