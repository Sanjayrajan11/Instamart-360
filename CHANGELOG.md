# Changelog

## 1.1.0, 26 December 2026

Weather now updates by itself in a new Live edition. The design and the company figures did not change.

**Live edition**
- A Windows task stores weather for seven cities in PostgreSQL every 15 minutes.
- Power BI reads it with DirectQuery, and the weather pages ask again every 15 minutes while they are open.
- The page keeps five times apart: weather model, API reply, database update, visual query and financial period.
- Freshness comes from the ingestion log. The report never says "up to date" after a failed or missing run.
- One setup window creates the database, the read-only login, the history copy and the task. No password is stored in a file.

**Portfolio edition**
- Opens without a login or a refresh. Its weather is marked as a snapshot, with the time it was received.

**Tests**
- 23 new tests for failures such as a lost connection, a wrong answer or a stopped database. 46 in total.

**Fixed**
- The "cyclic reference" error came back once in the Live edition. Its three live tables no longer share a parameter query.
- Overview and other pages do not depend on the weather database.

## 1.0.1, 25 December 2026

Technical fixes only. The design and the figures did not change.

- Refresh: tables load one at a time. Loading them side by side now and then stopped a refresh with a false "cyclic reference" error.
- Weather: when the service did not answer, one table held error rows and the page wrongly said "Connected". It now says that the weather is missing.
- Store Economics: a cost bar no longer stays highlighted after Reset.

## 1.0.0, 25 December 2026

First public version.

**Report**
- New Obsidian Emerald theme on all 15 pages, with one tooltip design.
- City Matrix shows names only for the ten best scores, the extremes and the city in focus. Views: 30 cities, top 10, top 5.
- Quarter labels read "Q1 FY25" everywhere.
- The quarter tooltip no longer adds store counts, averages or ratios.
- The quarter list offers only quarters with Instamart figures, and the sentences explain missing figures.

**Data**
- 57 Blinkit figures added from Eternal's letters. The dataset now holds 474 company figures.
- Three Blinkit figures corrected: contribution margin Q4 FY26 (4.2% to 5.4%), net order value Q1 FY26 (₹9,206 crore to ₹9,203 crore), adjusted EBITDA margin Q4 FY25 (-1.9% to -2.4%, now on net order value).

**Pipeline**
- Safe file replacement, a run lock and weather-only mode.
- Optional hourly Windows task and PostgreSQL loader.
- 23 automated tests and 28 DAX checks.

**Refresh**
- Fixed lookup tables moved from Power Query to DAX. A cold refresh fell from about 46 seconds to between 9 and 13.
