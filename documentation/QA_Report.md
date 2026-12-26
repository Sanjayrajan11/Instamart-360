# QA report: version 1.1.0

26 December 2026, Windows 11, Power BI Desktop (December 2026), PostgreSQL 17, Python 3.14.5.

| File tested | SHA-256 starts with |
|---|---|
| `Instamart_360_Portfolio_v1.1.0.pbix` | `b124ebbd5389` |
| `Instamart_360_Live_v1.1.0.pbix` | `cf5e747085ec` |

**36 tests: 31 PASS, 0 FAIL, 2 BLOCKED, 2 NOT TESTED, 1 NOT APPLICABLE.**

"Before" in the last column means that the item was tested in version 1.0.1 and its part of the report did not change. It was not tested again.

## Automatic weather

| Test | Status | Evidence |
|---|---|---|
| Windows task stores weather every 15 minutes | PASS | 11 runs worked: one from the setup, one started with the task and nine by schedule. One failed because the laptop was offline, and the next recovered |
| The page updates with no click, at least two cycles | PASS | Three cycles seen: 08:57, 09:57 and 10:12. See the [refresh validation report](Refresh_Validation_Report.md) |
| Repeated runs add no repeated hours | PASS | 0 repeated in all runs |
| SQLite history copied to PostgreSQL | PASS | Both hold 1,421 hours at 10:14 IST, from 18 December to 26 December 10:00 |
| Failure tests on PostgreSQL 17 | PASS | 10 of 10 database tests in a temporary database |
| Page header keeps the import time apart from the weather time | PASS | Header stayed at 08:39 while weather moved on |
| Overview works when the database login fails | PASS | All its visuals loaded while the weather visuals showed an error |
| Read-only login cannot change or read tables | PASS | Tested on PostgreSQL 16 in the cloud. Same script on the laptop |
| Wrong administrator password is refused by the server | PASS | The setup checks this before it starts |

## Model and calculations

| Test | Status | Evidence |
|---|---|---|
| 28 DAX checks against a separate Python calculation, Portfolio edition | PASS | 28 of 28, 0 mismatches, 6.4 seconds |
| The same 28 checks, Live edition | PASS | 28 of 28, 0 mismatches, 18.2 seconds. Slower because weather checks ask PostgreSQL |
| All 306 measures evaluate, both editions | PASS | Check 28 |
| Base case and Combined scenario | PASS | 1,386 and -₹1,40,145. 940 and +₹2,70,192. Calculated, not typed in |
| Relationships: no row without a parent, both editions | PASS | 13 relationships |
| Store counts, averages and ratios are never added | PASS | 15 metrics |

## Pages and interactions

| Test | Status | Evidence |
|---|---|---|
| Portfolio edition: 10 main pages, All cities weather and Help open without an error | PASS | Seen one by one |
| Store cost tile and Reset model, scenario and Reset, Top 5 and Reset matrix | PASS | Portfolio edition |
| Weather tooltip, quarter tooltip | PASS | Text of all tooltips is also covered by checks 21 to 23 |
| Live edition: the same 12 pages, and two pipeline stages | PASS | Seen one by one. Two texts were too long in the first build, now fixed |
| Page navigation in the Live edition | PASS | Data Health to Weather, each asks the database when it opens |
| Sliders, drill-through, city and pipeline parts, Ctrl choices | NOT TESTED | Before: passed in 1.0.1 |
| Phone layout | NOT APPLICABLE | Not in scope |

## Refresh and files

| Test | Status | Evidence |
|---|---|---|
| Live edition: 21 refreshes in a row | PASS | 21 of 21 after the fix |
| Live edition: saved, closed, opened again | PASS | Opened with data and login. No "security risk" question for the PBIX |
| Portfolio edition: refresh | PASS | Once. The model rules did not change after the 41 refreshes of 1.0.1 |
| Portfolio PBIX opens on its own, in an empty folder | PASS | A copy under another name in an empty folder. No login, no question, all data there, weather marked as a snapshot of 08:21 |
| PBIX, project files and scripts agree | PASS | Models rebuilt from the scripts are identical |
| Version 1.0.1 and the Master PBIX are kept | PASS | Backup of 25 December, same SHA-256 |

## Speed

| Test | Status | Evidence |
|---|---|---|
| Page opening time in 1.1.0 | NOT TESTED | Before: 1.3 to 1.8 seconds in 1.0.1. Pages looked complete within 5 to 8 seconds of the click, which was the waiting time of the test and not a measurement |
| One ingestion run | PASS | 0.9 to 1.2 seconds |

## Python and repository

| Test | Status | Evidence |
|---|---|---|
| Automated tests on Windows | PASS | 46 of 46: 36 in the test run and 10 database tests in the setup. In the first setup run, three tests could not start because Windows blocked the temp folder. They passed after the folder was changed |
| Repository copied to an empty folder: tests, pipeline, both models rebuilt | PASS | Cloud test computer. Figures equal, models identical |
| Secret and personal data scan, files and full history | PASS | No password, key, token, private email address, Windows user name or computer name, in any file or commit. Three matches are harmless test text |
| Links and pictures in the Markdown files | PASS | Every relative link opens a file that exists |

## Outside this laptop

| Test | Status | Evidence |
|---|---|---|
| Publish to Power BI Service | BLOCKED | No work or school account |
| Scheduled refresh in Power BI Service | BLOCKED | Also needs a data gateway |

## Open items

1. **"Cyclic reference" error, low risk.** It comes from Power BI itself. It stopped one of five refreshes of the first Live build and none of 21 after the fix. A stopped refresh keeps the old data.
2. **The local database connection is not encrypted.** PostgreSQL and Power BI run on the same computer. Set up SSL before you use another server.
3. **Live weather stops** when the laptop is off, asleep, offline or signed out.
4. **Weak data.** Store costs are 2024 broker estimates. City figures come from published copies.

Earlier results are in [the QA report of version 1.0.1](QA_Report_1.0.1.md).
