# Technical design

How the report is built, for the person who has to change it. Field lists are in the [data dictionary](dictionaries/Data_Dictionary.md) and every formula is in the [measure dictionary](dictionaries/Measure_Dictionary.md).

## At a glance

| Item | Value |
|---|---|
| Report file | `powerbi\Instamart_360_Final.pbix`, 4.3 MB |
| Editable source | `powerbi` (PBIP) |
| Pages | 15: 10 main, 2 support (Help, All cities weather), 3 tooltip |
| Visuals | 407 |
| Model | 64 tables, 300 measures, 13 one-way relationships, no calculated columns |
| Storage mode | Import |
| Page canvas | 1600 × 900 |

## Data flow

1. Python reads the raw files, writes them to SQLite by primary key, audits them and exports CSV files to `data\processed`.
2. Power Query reads those CSV files. The folder comes from one parameter, `ProjectRoot`.
3. Power Query also calls Open-Meteo at each refresh for seven cities: seven past days and two forecast days by hour.
4. A Windows task runs step 1 for weather only, once an hour. It writes to the database and the CSV files, not to an open report.
5. The weather queries read every cell inside a `try`, because Power Query reads cells late. If the weather call fails, the weather tables stay empty and the page says "Not connected". No value is filled in.

## Model

The main fact table has one row per company, quarter and metric. Each row keeps its source and evidence class. Facts link to `DimCompany`, `DimQuarter`, `DimMetric`, `DimCity` and `DimDate`, and filters run from dimension to fact only.

Slicers that drive a picture or a scenario use small tables with no relationship, such as `Cost Choice`, `Store View`, `City Focus`, `Weather Pick` and `ScenarioPreset`. A measure reads the choice with `SELECTEDVALUE` and a default. This keeps a picture choice from filtering the numbers.

## Adding up over several quarters

Each metric has a class in `DimMetric[Aggregation]`. The measures follow it, so a tooltip or total never adds numbers that have no sum.

| Kind of metric | Over several quarters |
|---|---|
| Orders, GOV, NOV, revenue, contribution, adjusted EBITDA | Added |
| Store count | Newest quarter |
| Average order value, revenue share, margins, results per order | Weighted: total of the upper part ÷ total of the lower part |
| Orders per store per day | Weighted by store days |
| Any other metric over several quarters | Blank |

## Lookup tables

22 small fixed tables, such as slicer lists, are DAX `DATATABLE` tables. They were Power Query tables before. This removes 22 parallel evaluations from each refresh.

## 3D pictures

Power BI has no built-in 3D model visual. The report uses Blender renders:

1. `assets\3d\source_scripts` builds each scene and renders one full picture per camera and one per highlighted part.
2. The full picture is part of the page background, so it stays sharp and costs no query.
3. Each highlight is a transparent AVIF layer under 24 KB. It is stored as text in the `Scene Image` table.
4. A measure joins the text for the chosen part and returns it inside an SVG image.

**Limit found in testing:** a visual read a measure of 28,910 characters but failed at 45,157 with "Failed to move the data reader to the next row". The longest layer here is 31,840 characters. Keep new layers below 32,000.

There are 48 pictures: 28 for the store (4 cameras, each with one full view and six costs), 6 for the pipeline, 6 for the city and 8 weather icons.

## City matrix

The dots are a scatter chart. The page can show 30, 10 or 5 cities, and a focus city is always shown. The quadrants, medians, axis labels and city names are one SVG image behind it. Names sit in positions worked out in advance by `label_place.py`, so none overlap. Names appear for the ten best scores, the cities at the ends of both axes and the city in focus. The tooltip names the rest. Density uses a log scale because it runs from 340 to 26,553 people per sq km.

If the size of the chart changes, change the plot margins in `build_report.py` too, or the dots and names will drift apart.

## Rebuild from source

Close Power BI first. `build_model.py` needs only Python 3.10 or newer. `build_report.py` also needs Pillow, `rsvg-convert` and the Inter font in `/usr/share/fonts/opentype/inter`, so run it on Linux or in WSL. It has not been run on Windows. The 3D scripts need Blender 5 as a Python module (`bpy`).

For small changes, edit the PBIX in Power BI Desktop instead.

```
cd powerbi/build
python3 build_model.py ../Instamart_360.SemanticModel
python3 build_report.py .. ../../assets
```

`build_report.py` replaces the `definition\pages` folder. Edits made by hand in Power BI Desktop are lost unless they are also made in the script. Then open the PBIP, refresh, and save a copy as PBIX.

## Test

`tests\dax\build_validation_query.py` works out expected results from the CSV files without using any measure and writes `Validate_All_Measures.dax`. Run it after new data is loaded, because the expected values change with the data. Then paste the query into DAX query view, or rebuild the model, which adds it as a tab.

## Known behaviour

- **Reset** clears a slicer. The quarter box then reads "All", which means "Latest", and no camera tile is lit. The default view is shown.
- Tables load one at a time (`maxParallelismPerRefresh` is 1, shown in Power BI as **Parallel loading of tables: One**). With side by side loading, a refresh now and then stopped with a false "cyclic reference" error. Do not set it back to Default.
- On Store Economics, a clear button lies over the cost bars. The bars drive nothing, and a clicked bar would stay highlighted after **Reset**. Because of it, the bars show no hover tooltip. Their values are printed beside them.
- In Power BI Desktop, buttons need Ctrl + click. In a published report a normal click works.
