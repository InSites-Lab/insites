# InSites 11.6 for Claude

<a name="the-plugin"></a>

## Plugin (Recommended)

1. Open [Customize](https://claude.ai/customize) → **Plugins → Add → Add marketplace**.
2. Choose **Add from a repository**, enter `InSites-Lab/insites` and add **insites**.
3. In a new chat, attach material about the place you want to assess, such as texts, photos or maps. Type **Start**.

<details>
<summary><strong>8 skills</strong></summary>

| Skill | What it does |
| --- | --- |
| [`assess`](plugin/skills/assess/SKILL.md) | Assess a place in stages, pausing for review |
| [`knowledge-graph`](plugin/skills/knowledge-graph/SKILL.md) | Map connections between approved findings |
| [`dashboard`](plugin/skills/dashboard/SKILL.md) | Explore one assessment in a dashboard |
| [`read-assessment`](plugin/skills/read-assessment/SKILL.md) | Analyse a completed assessment |
| [`read-collection`](plugin/skills/read-collection/SKILL.md) | Compare places and explore a collection dashboard |
| [`stage-spec`](plugin/skills/stage-spec/SKILL.md) | Create a standalone specification for one stage |
| [`claim-extractor`](plugin/skills/claim-extractor/SKILL.md) | Extract and classify claims from an assessment |
| [`export`](plugin/skills/export/SKILL.md) | Export the assessment and files from a saved session |

[Commands and auditor](plugin/README.md#what-it-contains)

</details>

Development version. Not yet validated for formal assessments.

<a name="the-single-file"></a>

## Single file (Alternative)

[Open InSites-single-file.md](https://raw.githubusercontent.com/InSites-Lab/insites/main/system/claude/InSites-single-file.md)

To use InSites without installing the plugin, add the specification to your Claude Project instructions. Use one edition per chat.

[Updates](plugin/README.md#updates) · [Adapt the plugin](../../docs/plugin-architecture.md) · [Source](../modules/README.md)
