# Requirement checklist: final release

Reviewed for version 1.1.0 on 26 December 2026. PASS means built and tested, or written and read through. BLOCKED means something outside this project is missing.

**52 requirements: 51 PASS, 1 BLOCKED, 0 FAIL, 0 NOT TESTED.** Single test cases that failed or were not run are in the [QA report](QA_Report.md).

## Premium visuals

| # | Requirement | Status | Note |
|---|---|---|---|
| 1 | 3D dark store with six zones | PASS | Store Economics |
| 2 | Choosing a cost lights up its zone, with cost, share and evidence | PASS | All six costs |
| 3 | Four camera angles | PASS | Fixed pictures, not a rotatable model |
| 4 | Reset for the store model | PASS | The cost bar highlight is fixed too |
| 5 | Density chart: city matrix with medians, log scale, lakh axis and legend | PASS | Reworked in this release |
| 6 | All 30 cities and outliers kept, no overlapping names | PASS | Names for the best ten, the extremes and the focus city. The tooltip names the rest |
| 7 | City list, Top 5, Top 10 or all, focus, Reset and tooltip | PASS | City Matrix |
| 8 | 3D pipeline with five stages and real log details | PASS | Data Health |
| 9 | "Status unavailable" when a log is missing | PASS | Tested with an isolated copy without logs. Three defects found and fixed |
| 10 | Temperature chart: Chennai by default, up to three cities | PASS | Weather |
| 11 | Seven small charts for all cities | PASS | All cities weather |
| 12 | Forecast styling, line at the current time, high and low markers | PASS | Weather |
| 13 | Weather cards, time filters, tooltip and icons | PASS | Weather |
| 14 | City cubes replaced by a 3D city with selectable parts, labelled illustrative | PASS | City Explorer |
| 15 | One colour theme on every page | PASS | Now Obsidian Emerald, in place of Midnight Aurora |

## Files and Power BI

| # | Requirement | Status | Note |
|---|---|---|---|
| 16 | Final PBIX on D drive, closed and reopened | PASS | Release folder |
| 17 | Original Master PBIX kept | PASS | Unchanged, same SHA-256 |
| 18 | Editable PBIP saved separately | PASS | Matches the PBIX |
| 19 | 3D source files on D drive | PASS | assets |
| 20 | Screenshots of every page | PASS | 16 pictures |
| 21 | Performance Analyzer run | PASS | 1.28 to 1.81 seconds a page |
| 22 | One Power BI window, no other program closed | PASS | One window left open |

## Data and calculations

| # | Requirement | Status | Note |
|---|---|---|---|
| 23 | Every measure checked for errors | PASS | 306 of 306, in both editions |
| 24 | Results compared with a separate calculation | PASS | 28 of 28 checks |
| 25 | Relationships, repeated keys and blanks checked | PASS | 0 problems |
| 26 | Company figures checked against filings | PASS | 316 verified, 158 recalculated, 0 open. It was 41 open before |
| 27 | Estimates and scenarios labelled | PASS | EST. and SIMULATION labels |
| 28 | Refresh works | PASS | 41 of 41 on the final file |

## Documents

| # | Requirement | Status | Note |
|---|---|---|---|
| 29 | README | PASS |  |
| 30 | Business requirements (BRD) | PASS | Version 1.2 |
| 31 | Executive report | PASS | Word and PDF |
| 32 | KPI definitions | PASS |  |
| 33 | Data and measure dictionaries | PASS | Rebuilt from the final model |
| 34 | Insights and recommendations | PASS |  |
| 35 | Technical design | PASS |  |
| 36 | Refresh and setup guides | PASS | Two guides |
| 37 | Presentation | PASS | Nine slides, PowerPoint and PDF |
| 38 | Resume points | PASS |  |
| 39 | Interview pack and demo scripts | PASS |  |
| 40 | QA report | PASS |  |
| 41 | Backups and progress log | PASS |  |

## Was waiting for Sanjay or an outside account

| # | Requirement | Status | Note |
|---|---|---|---|
| 42 | Python weather and letter check on Windows | PASS | 19:13 IST. 1,316 hourly rows, 30 letter values |
| 43 | Scheduled weather collection | PASS | Hourly task created. It started by itself at 20:07 IST |
| 44 | Scheduled refresh in Power BI Service | BLOCKED | Needs a work or school account, a gateway and permission to publish |
| 45 | Direct PostgreSQL connection | PASS | DirectQuery to PostgreSQL 17, with a read-only login |
| 46 | CPU, GPU, RAM and temperature readings | PASS | Recorded. Windows gives no processor core temperature to normal programs |

## Automatic weather, version 1.1.0

| # | Requirement | Status | Note |
|---|---|---|---|
| 47 | Weather updates in Power BI Desktop with no click on Refresh | PASS | Three cycles seen. Works on the open page |
| 48 | Ingestion about every 15 minutes with checks, retries and a log | PASS | One Windows task, no visible window |
| 49 | Last good weather stays after a failure, and the page says so | PASS | Failure tests, and one real internet outage |
| 50 | Five times shown apart, and no LIVE sign | PASS | Weather and Data Health |
| 51 | A portable edition without a login, marked as a snapshot | PASS | Portfolio edition |
| 52 | No password in any file | PASS | Windows Credential Manager and Power BI's own store |

## What is left, by kind

**A. Local requirements finished.** All 51 items marked PASS.

**B. Needs an outside account or a password**

- Power BI Service: work or school account, data gateway, permission to publish.

**C. Unresolved defects**

None known. The "cyclic reference" refresh error came back once in the first Live build. It did not appear in 21 refreshes after the fix. The remaining risk is described in the QA report.

**D. Not tested**

Nothing from the requirements list.

**E. Optional extras, not built**

- Scheduled cloud refresh, row-level security and a phone layout.
- A screen recording. The demo scripts and 16 screenshots cover the walkthrough.

## Reference pictures

The screenshots mentioned in the briefs did not arrive. The design follows the written colour list and the visuals already in the report.
