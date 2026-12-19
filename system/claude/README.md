# InSites 11.6 for Claude

## The plugin

1. Open [Customize](https://claude.ai/customize) → **Plugins → Add → Add marketplace**.
2. Choose **Add from a repository**, enter `InSites-Lab/insites` and add **insites**.
3. In a new chat, attach material about the place you want to assess, such as texts, photos or maps. Type **Start**.

<div dir="rtl">

1. פתחו את [Customize](https://claude.ai/customize) ובחרו <strong dir="ltr">Plugins → Add → Add marketplace</strong>.
2. בחרו **Add from a repository**, הזינו `InSites-Lab/insites` והוסיפו את **insites**.
3. בשיחה חדשה צרפו מסמכי מידע על מקום להערכה (טקסטים, תמונות, מפות וכדומה). כתבו **התחל**.

</div>

<details>
<summary><strong>8 skills · שמונה מיומנויות</strong></summary>

| Skill | What it does | שימוש |
| --- | --- | ---: |
| [`assess`](plugin/skills/assess/SKILL.md) | Assess a place in stages, pausing for review | הערכה בשלבים עם עצירה לאישור |
| [`knowledge-graph`](plugin/skills/knowledge-graph/SKILL.md) | Map connections between approved findings | יצירת גרף ידע מהממצאים שאושרו |
| [`dashboard`](plugin/skills/dashboard/SKILL.md) | Explore one assessment in a dashboard | הצגת הערכה אחת בדשבורד |
| [`read-assessment`](plugin/skills/read-assessment/SKILL.md) | Analyse a completed assessment | ניתוח הערכה קיימת |
| [`read-collection`](plugin/skills/read-collection/SKILL.md) | Compare places and explore a collection dashboard | השוואת מקומות והצגת דשבורד לאוסף |
| [`stage-spec`](plugin/skills/stage-spec/SKILL.md) | Create a standalone specification for one stage | הפקת מפרט עצמאי לשלב אחד |
| [`claim-extractor`](plugin/skills/claim-extractor/SKILL.md) | Extract and classify claims from an assessment | חילוץ טענות מהערכה וסיווגן |
| [`export`](plugin/skills/export/SKILL.md) | Export the assessment and files from a saved session | ייצוא ההערכה והקבצים משיחה שמורה |

[Commands and auditor · פקודות ובקרת סימון](plugin/README.md#what-it-contains)

</details>

Development version. Not yet validated for formal assessments.<br>
גרסת פיתוח שטרם נבדקה לשימוש בהערכות רשמיות.

## The single file

[Open the 11.6 specification · פתיחת המפרט המלא](https://raw.githubusercontent.com/InSites-Lab/insites/main/system/claude/V-11.6/InSites-claude-v11.6.md)

For a Claude Project, use the file as project instructions. Use only one edition per chat.<br>
בפרויקט ב־Claude אפשר להשתמש בקובץ כהוראות הפרויקט. השתמשו בגרסה אחת בלבד בכל שיחה.

[Updates · עדכונים](plugin/README.md#updates) · [Adapt the plugin · התאמת התוסף](../../docs/plugin-architecture.md) · [Source · קובצי המקור](../modules/README.md)
