# Refresh validation report: version 1.1.0

Question: does the weather in the Live edition update by itself, with no click on Refresh?

**Result: PASS on the author's laptop.** The page updated by itself in every cycle that was looked at. Nobody selected Refresh, and no script clicked or typed.

Tested on 26 December 2026 in Power BI Desktop (December 2026) on Windows 11, with PostgreSQL 17 on the same computer. The saved file `Instamart_360_Live_v1.1.0.pbix` was opened and left on the Weather page. All times are IST.

## Automatic cycles

| Page asked the database at | Weather model time | Stored in PostgreSQL at | Chennai | How it was seen |
|---|---|---|---|---|
| 08:42:09, page opened | 08:30 | 08:33:09 | 26.0°C | Starting point |
| **08:57:06** | 08:45 | 08:48:03 | 26.3°C | Screen checked at 08:57:40 |
| **09:57:06** | 09:45 | 09:48:03 | 27.5°C | Screen checked at 10:02 |
| **10:12:06** | 10:00 | 10:03:08 | 27.8°C | Screen checked at 10:12:40 |

The page refresh is set to 15 minutes, and the times above keep that rhythm to the second. The cycles between 09:12 and 09:42 were not looked at, because the test computer could not be reached then.

**Age of the weather on the page:** 9 minutes right after a page refresh in this run, and 24 minutes just before the next one. The two 15-minute clocks are independent, so the age can reach about 30 minutes.

## Ingestion runs

| Run | Result | Model time | New hours | Total time |
|---|---|---|---|---|
| 07:34:35, setup | SUCCESS | 07:30 | 0 | 0.9 s |
| 07:35:55 | SUCCESS | 07:30 | 0 | 0.9 s |
| 07:48:03 | SUCCESS | 07:45 | 0 | 0.9 s |
| 08:03:03 | SUCCESS | 08:00 | 7 | 0.9 s |
| 08:18:03 | SUCCESS | 08:15 | 0 | 0.9 s |
| 08:33:09 | SUCCESS | 08:30 | 0 | 1.2 s |
| 08:48:03 | SUCCESS | 08:45 | 0 | 0.9 s |
| 09:03:03 | SUCCESS | 09:00 | 7 | 0.9 s |
| 09:18:19 | **FAILED** after 3 attempts | | 0 | |
| 09:33:03 | SUCCESS | 09:30 | 0 | 0.9 s |
| 09:48:03 | SUCCESS | 09:45 | 0 | 0.9 s |
| 10:03:08 | SUCCESS | 10:00 | 7 | 0.9 s |

Seven new hours at each full hour is one for each city. No run added a repeated hour. At 10:14 PostgreSQL and the separate SQLite history both held 1,421 hours, from 18 December.

**The failure at 09:18 was real.** The laptop had no internet connection. The run made its three attempts, logged the reason and changed no weather row. The next run worked without help.

## What this does not prove

- It was tested on one computer over one morning, not over days.
- Only the open page asks the database. Another page asks when you open it.
- Imported tables did not refresh, and the page header says so: it kept "Imported data refreshed 08:39" in every cycle.
- Nothing was tested in Power BI Service.

## Failure tests in a temporary database

| Case | Result |
|---|---|
| Service cannot be reached | PASS. Two attempts, logged, last good rows kept |
| Service does not answer in time | PASS. Same |
| Nine kinds of wrong answer: missing city, wrong place, missing block, missing value, text for a number, impossible value, short list, repeated hour, time in the future | PASS. All refused before the database |
| The same answer twice | PASS. No repeated row |
| A corrected value arrives | PASS. The old value is replaced |
| A database rule breaks during storage | PASS. Everything undone |
| The connection is cut during storage | PASS. Everything undone, next run works |
| Nothing stored for two hours | PASS. Status says `Stale` |
| An older answer after a newer one | PASS. The newer stays |
| PostgreSQL cannot be reached | PASS. Logged to the file, never called a success |
| Two runs at once | PASS. The second ends at once |
| No stored password | PASS. Clear message in the log |

These use test values in a database that is deleted afterwards. The real PostgreSQL service was never stopped.

## Manual refresh of the imported tables

| Build | Refreshes | Result |
|---|---|---|
| First Live build | 5 | 4 worked. One stopped with "cyclic reference" at the table `LiveCurrent` |
| Final Live build, without the shared parameter | 21 in a row | All worked |
