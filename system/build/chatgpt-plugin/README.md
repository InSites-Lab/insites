# Build InSites Web

From the repository root with Python 3.10 or later, run `python system/build/chatgpt-plugin/build.py --check` to verify a checkout without writing files. Omit `--check` to rebuild the [plugin](../../chatgpt/plugin/) and both downloads. The unversioned ZIP preserves existing links and contains the same bytes as the release.

Edit the [shared modules](../../modules/) for analytical changes. The build reads the [Claude skill map](../claude-plugin/skills.json) and stage footer. It verifies the skill names and checks that each Web stage matches the corresponding text after the Claude wrapper. Keep the Claude plugin current before rebuilding Web.

Edit the templates here for ChatGPT routing, HTML delivery and exports. ChatGPT uses the transcript the user supplies and handles questions pasted from the viewer. These host features differ from the Claude integration. The build does not modify Claude files.
