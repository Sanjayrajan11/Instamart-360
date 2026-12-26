# Project setup guide

For a Windows computer with Power BI Desktop. Python 3.10 or newer is needed only for the pipeline.

## 1. Open the report

1. Run `automation\scheduler\8_connect_report.bat` with Power BI closed. It writes your folder into `ProjectRoot`. You can also choose **Transform data > Edit parameters** and type it. It is the only path in the model.
2. Open the project file `powerbi\Instamart_360.pbip`, or the single file `Instamart_360_Portfolio_v1.1.0.pbix`.
3. Select **Refresh**. For `api.open-meteo.com` choose **Anonymous**, then **Connect**. The service is public and needs no key.
4. If a privacy question appears, choose **Public** for the weather service and **Organizational** for the project files.

In Power BI Desktop, hold Ctrl to use the buttons on a page. In a published report a normal click works.

## 2. Set up Python

Run `automation\scheduler\1_setup_environment.bat` once. It creates an environment inside the project and installs the packages in `requirements.txt`. The result is in `automation\logs\setup.log`.

| File in `automation\scheduler` | What it does |
|---|---|
| `0_first_run.bat` | Runs files 1 to 5 one after the other, including the hourly task |
| `1_setup_environment.bat` | Creates the Python environment |
| `2_run_pipeline.bat` | Runs the full pipeline once |
| `3_schedule_weather.bat` | Creates the hourly weather task |
| `4_run_tests.bat` | Runs the automated tests. Ten database tests are skipped here, because file 9 runs them |
| `5_system_check.bat` | Records processor, memory, graphics and disk load |
| `6_remove_schedule.bat` | Removes the hourly task |
| `7_load_postgresql_optional.bat` | Copies the data into your own PostgreSQL server |
| `8_connect_report.bat` | Points `powerbi\Instamart_360.pbip` at this folder |
| `9_setup_postgresql.bat` | Sets up live weather once: database, logins, history, tests and the 15-minute task |
| `10_start_live_task.bat` | Starts the 15-minute task again, without a password |

## 3. PostgreSQL (optional)

**Live weather:** follow the [live weather guide](Live_Weather_Guide.md). It uses its own database, `instamart_360`.

**Company data:** the project works with SQLite, so the steps below are a choice.

1. Create an empty database, for example `instamart360`.
2. Run `7_load_postgresql_optional.bat` and type the server details. The password is not shown and not saved.
3. The script loads the tables and compares every row count with SQLite.

The report keeps reading the published CSV files, so it works with either database.

## 4. Rebuild the report from its scripts

Close Power BI first.

```
cd powerbi/build
python build_model.py ../Instamart_360.SemanticModel
python build_report.py .. ../../assets
```

`build_model.py` needs only Python. `build_report.py` also needs Pillow, `rsvg-convert` and the Inter font, so run it on Linux or WSL. For small edits, use Power BI Desktop.

## 5. If something goes wrong

| What you see | What to do |
|---|---|
| "Could not find a part of the path" during refresh | Correct `ProjectRoot` (step 1) |
| "A cyclic reference was encountered" | Close the message and refresh again. The old data stays. Then check that **Options > Current file > Data load > Parallel loading of tables** is set to **One** |
| Weather says "Not connected" | Check the internet connection and refresh. Company figures are not affected |
| Data Health says "Status unavailable" | Run the pipeline once. The page reads its logs |
| "Python 3.10 or newer was not found" | Install Python from python.org, then run file 1 again |
| `PARTIAL` at the end of a run | An internet step failed and the rest finished. The log names the step |
