# Refresh and automation guide

## What refreshes, and how

| Part | Source changes | How it is updated |
|---|---|---|
| Company figures | Once a quarter | You add the new letter (below), run the pipeline and refresh |
| Weather on the report pages | Every 15 minutes at the source | Each time you select **Refresh** in Power BI |
| Weather history in the database | Every hour | The Windows task, while you are signed in and online |
| The open report | At each refresh | By hand. The hourly task never opens or refreshes Power BI |

Nothing in this project is a live feed of Instamart operations. Swiggy does not publish one.

## The hourly weather task

- **Name:** Instamart360 Hourly Weather. It runs at seven minutes past each hour.
- **Rights:** your own account, no administrator rights, no stored password.
- **Limits:** it stops after five minutes, and it skips a start while another run is active.
- **Repeats:** hours are stored by city and time, so running it again adds no repeated rows.
- **Create it:** `automation\scheduler\3_schedule_weather.bat`
- **Remove it:** `automation\scheduler\6_remove_schedule.bat`. The stored history stays.

To check it, open Task Scheduler and look at **Last Run Result**. `0x0` means success. The monthly log is in `automation\logs`.

## Add a new quarter

1. Read the new shareholder letters.
2. Add the figures to `data\raw\quarterly_long.csv`.
3. Add each figure again, with its page and link, to `data\sources\official_extract.csv`. This second entry is the check.
4. Run `automation\scheduler\2_run_pipeline.bat`. A difference shows as `MISMATCH`.
5. Refresh the report. "Latest" moves to the new quarter by itself.
6. Run `python tests/dax/build_validation_query.py`, then paste the new query into DAX query view. The expected values change with the data.

## Refresh results on 25 December 2026

| Time (IST) | Report version | Start | Result |
|---|---|---|---|
| 19:42 | Final | Cold: Power BI had just been opened | Success |
| 19:42 | Final | Warm | Success |
| 19:42 | Final | Warm | Success |
| 19:42 to 19:43 | Final | Warm | Success |
| 19:43 | Final | Warm | Success |
| 19:47 | Final, saved PBIX reopened | Cold | Success |

Each warm refresh finished within 12 seconds and the cold ones within 19. The times are the longest possible values, because Power BI shows no exact duration. The same evening, 13 refreshes of earlier versions also worked.

**The earlier error.** One of 11 refreshes in the afternoon stopped with "A cyclic reference was encountered". The table it named refers to no other table. I could not repeat the error, so its cause is not proved. To lower the risk, 22 fixed lookup tables moved from Power Query to DAX. That removed 22 parallel steps and cut a cold refresh from about 46 seconds to between 9 and 13 in timed runs. No refresh has failed since.

## Scheduled refresh in Power BI Service

This was not set up. It needs:

1. a work or school Microsoft account with Power BI
2. an on-premises data gateway on a computer that stays on
3. the project files on that computer, in the folder named in `ProjectRoot`

With these in place: publish the PBIX, open **Settings** on its semantic model, choose the gateway, enter the file and web credentials (**Anonymous** for Open-Meteo) and set the times.
