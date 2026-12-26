# QA report: final release

File tested: `Instamart_360_Final.pbix`, saved 25 December 2026, 21:38 IST. SHA-256 `637e83cb...c38126`. It was saved, closed, reopened, refreshed and tested in Power BI Desktop (December 2026) on Windows 11.

**69 tests: 64 PASS, 0 FAIL, 3 BLOCKED, 0 NOT TESTED, 2 NOT APPLICABLE.**

Two of these tests hold a group of automatic checks: 28 DAX checks and 23 Python tests. All of them passed.

Where a test was seen:

- **Final file:** in the saved report, or in the 19:50 version for parts that did not change after it. After 19:50 only four technical things changed: the weather error check, one table at a time, the clear button over the cost bars, and this report.
- **Same evening build:** between 18:40 and 19:40 IST, on pages that did not change afterwards. The last changes were sentences for early quarters, the quarter list, one chart subtitle and two warning texts.


## Model and calculations

| Test | Status | Seen in | Evidence |
|---|---|---|---|
| 28 validation checks in DAX query view compare the model with a separate Python calculation | PASS | Final file | 28 of 28, 0 mismatches, 6.1 seconds, 21:40 IST |
| All 300 measures evaluate without an error | PASS | Final file | Check 28 |
| Every KPI card, trend, previous quarter and growth value, for all 11 quarters | PASS | Final file | 510 values, checks 1 to 4 |
| Scenarios, sliders, break-even grid and cost per order | PASS | Final file | 112 values, checks 6 to 9 |
| City indices, score, rank and medians for 30 cities | PASS | Final file | 212 values, checks 10 and 11 |
| Competitor charts | PASS | Final file | 135 values, check 12 |
| Several quarters at once: orders are added, store counts take the newest quarter, ratios are weighted | PASS | Final file | 52 values, check 19 |
| Store counts, averages and ratios are never added | PASS | Final file | 15 metrics, check 20 |
| Tooltip text for each quarter, city and sixth weather hour | PASS | Final file | 403 items, checks 21 to 23 |
| EBITDA bridge adds up in every quarter where it is shown | PASS | Final file | 9 quarters, check 26 |
| Generated sentences have no missing number, in any quarter | PASS | Final file | 312 sentences, check 25 |
| Facts: no repeated key and no blank value | PASS | Final file | 474 rows, check 17 |
| Relationships: no row without a parent | PASS | Final file | 13 relationships, check 18 |
| Reference results: Base 1,386 and -₹1,40,145. Combined 940 and +₹2,70,192. ₹780 basket 975 and +₹2,24,165 | PASS | Final file, checks 6 and 7. Seen on screen in the same evening build | None of these figures is typed into the report |

## Pages and interactions

| Test | Status | Seen in | Evidence |
|---|---|---|---|
| 11 pages open with no error visual, clipped heading or overlap: ten main pages and All cities weather | PASS | Final file | Screenshots 01 to 13 |
| Help page opens | PASS | Final file | Five text panels, all readable |
| Sidebar buttons, Home, Reset and Back | PASS | Same evening build | Ctrl + click in Desktop. A normal click in a published report |
| Reporting quarter Q4 FY26 on every page that has it | PASS | Same evening build | GOV ₹7,881 Cr, EBITDA -₹858 Cr |
| Oldest quarter, Q4 FY24 | PASS | Final file | Cards, charts and sentences explain what is missing |
| QoQ and YoY switch, metric explorer list | PASS | Same evening build | Financial Analytics |
| Store: each of the six costs, four cameras, Reset model | PASS | Final file | Each cost lights up its zone and shows its own cost and share. Reset was seen in the same evening build |
| Store: a cost bar is clicked with and without a chosen tile, then Reset | PASS | Final file | No bar stays highlighted. All six colours come back |
| Store: two costs chosen with Ctrl | PASS | Same evening build | The whole store is shown, with no error |
| Simulator: scenarios, typed slider value and Reset | PASS | Same evening build | Base, Combined and ₹780 basket. In the final file: ₹80 delivery cost shows "Not possible", and Reset brings back 1,386 |
| Expansion: score weights and Reset | PASS | Final file | Market size 80 changes the order. Reset brings Delhi back to 78 |
| Matrix: All 30, Top 10, Top 5, focus on one city, Reset matrix | PASS | Same evening build | Kochi and Amritsar |
| Matrix: a focus city outside the chosen top 5 | PASS | Same evening build | Amritsar is added to the five, with its ring and card |
| Drill-through from Expansion to City Explorer, then Back | PASS | Same evening build | Right-click on a city bar |
| City model parts | PASS | Final file | Dark store, Homes, Offices and shops, New site. Delivery routes in the same evening build |
| Pipeline stages and their logs | PASS | Final file | All five stages |
| Weather: change of city, time ranges, up to three cities, Reset | PASS | Same evening build | Delhi, 7 days, three-city comparison |
| Weather: two city tiles chosen with Ctrl | PASS | Final file | The title says "Choose one city. Showing Chennai" |
| Two quarters chosen with Ctrl | PASS | Final file | The header says "Choose one quarter. Showing Q2 FY27" |
| Missing pipeline logs | PASS | Isolated copy, 19:17 IST | Data Health says "Status unavailable" and shows -- in the cards |
| Refresh with no weather service | PASS | Isolated copy, 21:23 IST | The refresh finishes, company figures load, and three pages say the weather is missing. The first try found a false "Connected" message, now fixed |
| Pipeline with no weather service | PASS | Isolated copy, 21:16 IST | Run marked PARTIAL. All 1,330 stored hours kept |
| Phone layout | NOT APPLICABLE |  | Not in scope. The canvas is 1600 × 900 |

## Tooltips, seen by pointing at a chart

| Test | Status | Seen in | Evidence |
|---|---|---|---|
| Quarter: Q2 FY26 on Overview shows that quarter only | PASS | Final file | 1,102 stores, 1,025 orders a store. Screenshot 16 |
| City: Bengaluru | PASS | Final file | Screenshot 14 |
| City: Chennai, Delhi and Hyderabad | PASS | Same evening build | Name, score, rank and density match check 22 |
| City: Mumbai and Rajkot, a lower ranked city | PASS | Same evening build | Rajkot is class Watch |
| Weather: forecast hour, one city | PASS | Final file | Screenshot 15 |
| Weather: past hour, three-city comparison and All cities page | PASS | Same evening build | Marked "Past, modelled" or "Forecast" |
| Tooltip pages opened directly | PASS | Same evening build | They show a labelled preview and no added-up averages |

## Refresh

| Test | Status | Seen in | Evidence |
|---|---|---|---|
| 40 refreshes in a row, and one after reopening the saved PBIX | PASS | Final file | 41 of 41. See the log below |
| Tables load one at a time in the saved PBIX | PASS | Final file | Options shows "One (disable parallel loading)" after reopening |
| "Cyclic reference" error reproduced and removed | PASS | Final file | Came back at 21:26 on the sixth refresh of the version before. Gone in 41 refreshes with one table at a time. The fault is inside Power BI, so this is strong evidence and not proof |

## Speed, Performance Analyzer at 19:23 IST

| Test | Status | Seen in | Evidence |
|---|---|---|---|
| Every page opens in under 3 seconds | PASS | Same evening build | 1.28 to 1.81 seconds |
| Slowest visual under 2 seconds | PASS | Same evening build | 1.21 seconds |
| Slowest query under 1 second | PASS | Same evening build | 0.65 seconds. Mean of 169 queries 0.06 seconds |

## Python, SQL and automation

| Test | Status | Seen in | Evidence |
|---|---|---|---|
| Automated Python tests on Windows | PASS | Windows 11, Python 3.14.5 | 23 of 23. The first run had 5 errors, because Windows blocked the default temp folder. Tests now use a folder inside the project |
| Full pipeline on Windows | PASS | 19:13 IST | SUCCESS in 3.9 seconds: letter check, audit, weather, 8 quality checks, publish |
| Weather API from Python | PASS | 19:13 IST | 1,316 hourly rows, 7 cities |
| Second run adds no repeated rows | PASS | 19:13 IST | 1,316 rows before and after |
| Scheduled task created and run once by Windows | PASS | 19:14 IST | Last result 0 |
| Scheduled task keeps running by itself | PASS | 20:07 and 21:07 IST | Both runs SUCCESS. 14 new hours, no repeats, all 1,316 earlier hours still there with the same temperatures |
| PostgreSQL loader against a real server | PASS | PostgreSQL 16.16 in the cloud test environment | 9 tables, row counts equal to SQLite |
| PostgreSQL on this laptop | BLOCKED |  | PostgreSQL 17 runs here, but the password is not known. Sanjay can type it once in 7_load_postgresql_optional.bat |
| Processor, memory, graphics and disk readings | PASS | 19:14 IST | CPU 3%, RAM 82% of 15.2 GB, GPU 0% at 50°C, D drive 212 GB free |
| Processor core temperature | NOT APPLICABLE |  | Windows gives no core sensor to normal programs. The ACPI thermal zone read 55.9°C |

## Files

| Test | Status | Seen in | Evidence |
|---|---|---|---|
| PBIX saved, closed, reopened and refreshed | PASS | Final file | 21:38 to 21:41 IST |
| PBIX, PBIP and GitHub copy hold the same report | PASS | Final file | 423 report files match. Differences are only defaults that Power BI writes when it saves. Same validation query |
| Original Master PBIX unchanged | PASS |  | Same SHA-256 before and after |
| GitHub folder rebuilt in an empty folder: pipeline, tests and model | PASS | Windows, 20:20 IST | New folder on D drive. Setup, 23 of 23 tests and a full pipeline run worked. In a second empty folder in the cloud, the model rebuilt from its script was identical |
| GitHub copy opens and refreshes in Power BI | PASS | 20:22 IST | Version 1.0.0 of the copy. Version 1.0.1 was not opened again. Its report and model come from the same files as the tested PBIX, with only the folder names changed |
| Secret and personal data scan of the GitHub folder and its full history | PASS |  | No password, key, token, private email address, Windows user name, computer name, cache, log or database file, in any commit |
| README links and pictures | PASS |  | Every relative link in the Markdown files opens a file that exists |

## Outside this laptop

| Test | Status | Seen in | Evidence |
|---|---|---|---|
| Publish to Power BI Service | BLOCKED |  | Power BI Desktop is not signed in, and publishing was not allowed |
| Scheduled refresh in Power BI Service | BLOCKED |  | Needs a work or school account and a data gateway. No gateway is installed |

## Refresh log, final report

| Time (IST) | Refreshes | Longest possible duration | Result |
|---|---|---|---|
| 21:29 | 1, cold start | 20 s | Success |
| 21:29 to 21:35 | 39, warm | 8 s each, 13 s for the first | Success |
| 21:40 | 1, saved PBIX reopened | 18 s | Success |

Records after each refresh: 474 company figures and 1,680 weather hours. The version before this one failed on one of six refreshes at 21:26.

## Open items

1. **Remaining risk, low.** The "cyclic reference" error comes from Power BI itself. It has not come back in 41 refreshes with the new setting. A stopped refresh keeps the old data.
2. **Normal Power BI behaviour.** Other charts, such as the Cost mix ring, keep a clicked part highlighted until it is clicked again. Reset clears the choices in tiles and lists.
3. **Small trade-off.** The cost bars show no hover tooltip. Their values are printed on the chart.
4. **Weak data.** Store costs are 2024 broker estimates. City figures come from published copies.
5. **Scheduled weather** runs only while the laptop is on, online and signed in.

## Defects found and fixed in this release

| Defect | Fix |
|---|---|
| The quarter tooltip added store counts, averages and ratios when it covered more than one quarter | Each metric now has a class: added, newest quarter or weighted |
| Early quarters gave sentences with missing numbers, such as "Contribution was ₹ Cr" | Sentences now say what was not reported. A check covers all 312 combinations |
| The quarter list offered three quarters with no Instamart figures | The list holds only quarters with figures |
| "523 net new stores were added" in the first quarter | It now gives the store count, because there is no earlier quarter |
| Three Blinkit figures from a tracker were wrong | Replaced from Eternal's letters |
| Missing logs showed 0 failures instead of nothing | Cards show -- and the panel says "Status unavailable" |
| Two tiles chosen together gave no message | The title asks for one city or one quarter |
| Cut-off quarter labels, heatmap headings and long subtitles | Wider visuals and shorter text |
| With no weather service, the page said "Connected. 7 cities received" over empty charts | Every cell is now read inside the error check |
| Refresh stopped now and then with "cyclic reference" | Tables load one at a time |
| A clicked cost bar stayed highlighted after Reset | A clear button covers the bars, which drive nothing |
| Navy pictures on emerald pages | Colours of the renders and the map changed |
| Python tests failed on Windows in the default temp folder | Tests use a folder inside the project |
