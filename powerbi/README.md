# Power BI files

| Item | What it is |
|---|---|
| `Instamart_360.pbip` | Portfolio edition. Everything is imported. Start here |
| `Instamart_360_Live.pbip` | Live edition. Weather comes from your own PostgreSQL. See the [live guide](../documentation/Live_Weather_Guide.md) |
| `Instamart_360.Report`, `Instamart_360_Live.Report` | The report: pages, visuals and pictures |
| `Instamart_360.SemanticModel`, `Instamart_360_Live.SemanticModel` | The semantic model: tables, relationships and 306 measures in `model.bim` |
| `theme` | The Obsidian Emerald theme file |
| `build` | Python scripts that generate these folders |
| `Instamart_360_Portfolio_v1.1.0.pbix` | The finished Portfolio edition in one file, for viewing. 4 MB |

Keep each `.pbip` file and its two folders side by side, because they point to each other by relative path.

## Before the first refresh

The model reads files through one parameter, `ProjectRoot`. Close Power BI and run `automation\scheduler\8_connect_report.bat`, or run `python powerbi/set_project_root.py`. You can also change it in Power BI under **Transform data > Edit parameters**.

Run `python powerbi/set_project_root.py --reset` before you commit, so that your own folder name stays out of the repository.

## The PBIX

It opens with its data and needs no other file, login or refresh. Its weather is a snapshot. Its parameter still points to the author's folder layout, so a refresh in the PBIX will not find the files. Refresh the PBIP instead, and use **Save as** if you want your own PBIX.

It is small enough for Git today. If it grows past 50 MB, attach it to a GitHub release and remove it from this folder.
