# Refresh and automation guide

## What refreshes, and how

| Part | Source changes | How it is updated |
|---|---|---|
| Company figures | Once a quarter | You add the new letter (below), run the pipeline and refresh |
| Weather, Live edition | Every 15 minutes at the source | By itself: the Windows task fills PostgreSQL, and the open weather page asks again every 15 minutes |
| Weather, Portfolio edition | Every 15 minutes at the source | Only when you select **Refresh**. Until then it is a snapshot |
| Weather history in SQLite | Every hour | The Windows task, while you are signed in and online |
| Imported tables in an open report | Once a quarter | By hand. The task never opens Power BI and never refreshes imported tables |

Nothing in this project is a live feed of Instamart operations. Swiggy does not publish one.

## The weather task

- **Name:** Instamart360 Hourly Weather. There is one task with two settings.
- **Live:** every 15 minutes into PostgreSQL, and once an hour into SQLite. Set by `9_setup_postgresql.bat` or `10_start_live_task.bat`.
- **Hourly:** once an hour into SQLite only, at seven minutes past. Set by `3_schedule_weather.bat`.
- **Rights:** your own account, no administrator rights, no stored password.
- **Limits:** it stops after five minutes, and it skips a start while another run is active.
- **Repeats:** hours are stored by city and time, so running it again adds no repeated rows.
- **Remove it:** `automation\scheduler\6_remove_schedule.bat`. The stored history stays.

To check it, open Task Scheduler and look at **Last Run Result**. `0x0` means success. The monthly log and `live_weather.log` are in `automation\logs`. The design is explained in the [live weather guide](Live_Weather_Guide.md).

## Add a new quarter

1. Read the new shareholder letters.
2. Add the figures to `data\raw\quarterly_long.csv`.
3. Add each figure again, with its page and link, to `data\sources\official_extract.csv`. This second entry is the check.
4. Run `automation\scheduler\2_run_pipeline.bat`. A difference shows as `MISMATCH`.
5. Refresh the report. "Latest" moves to the new quarter by itself.
6. Run `python tests/dax/build_validation_query.py`, then paste the new query into DAX query view. The expected values change with the data.

## Refresh results on 25 December 2026, version 1.0.1

| Time (IST) | Refreshes | Result |
|---|---|---|
| 21:29 to 21:35 | 40 in a row, the first after a cold start | 40 of 40 worked |
| 21:40 | 1, after the saved PBIX was opened again | Worked |

A warm refresh took up to 8 seconds and a cold one up to 20.

**The "cyclic reference" error.** It stopped one of 11 refreshes in the afternoon, and it came back at 21:26, on the sixth refresh of a test. The model has no circular reference: every Power Query table uses only the folder parameter. The error appeared only while Power BI loaded tables side by side, and each time on a table that is correct. Other Power BI users report the same pattern and the same remedy. The model now loads one table at a time.

**Version 1.1.0, 26 December.** The error stopped one of five refreshes of the first Live build, at a live table. The three live tables shared a parameter query for the server name. The address is now written in each table, and 21 refreshes in a row worked. See the refresh validation report.

**Remaining risk: low.** 41 refreshes without the error are strong evidence, not proof, because the fault is inside Power BI. A stopped refresh keeps the old data. If it ever returns, close the message and refresh again. Keep **Options > Current file > Data load > Parallel loading of tables** on **One**.

## No internet

Tested at 21:23 IST in a separate copy whose weather address does not exist. The refresh finished. All company figures loaded, and the weather pages said "Weather API did not answer at the last refresh". The pipeline was tested the same way: it marked the run `PARTIAL` and kept all 1,330 stored weather hours.

## Scheduled refresh in Power BI Service

This was not set up. It needs:

1. a work or school Microsoft account with Power BI
2. an on-premises data gateway on a computer that stays on
3. the project files on that computer, in the folder named in `ProjectRoot`

With these in place: publish the PBIX, open **Settings** on its semantic model, choose the gateway, enter the file and web credentials (**Anonymous** for Open-Meteo) and set the times.
