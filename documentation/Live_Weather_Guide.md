# Live weather: design and setup

This guide covers the Live edition: weather goes from Open-Meteo to PostgreSQL, and Power BI reads it with DirectQuery. The Portfolio edition does not need any of this.

## The two editions

| | Portfolio edition | Live edition |
|---|---|---|
| For | Recruiters and anyone who wants to look | The author's computer, or yours after the setup |
| Weather | Stored in the file, with the time it was received | Read from PostgreSQL while you look |
| Company figures, costs, cities, scenarios | Imported | Imported, exactly the same |
| Opens without a login | Yes | No, it needs the read-only database login |
| Updates by itself | No | Weather only |

## How a weather value travels

1. The Windows task **Instamart360 Hourly Weather** starts every 15 minutes. It keeps its old name, so there is one task and not two.
2. Python asks Open-Meteo for seven cities: current values, the past seven days and the forecast to the end of the day after tomorrow.
3. The answer is checked. Every city must be there, in the right place, with possible values. One wrong value rejects the whole answer.
4. One database transaction stores everything. A reader sees the old rows or the new rows, never a mix.
5. Power BI holds no copy of this weather. Its weather visuals ask PostgreSQL again every 15 minutes while their page is open.

Once an hour the same task also updates the SQLite history and the CSV files, as in earlier versions.

## Five times that are kept apart

| Name on the page | Meaning | Where it comes from |
|---|---|---|
| Weather model | The moment the weather value describes | Open-Meteo, a new value every 15 minutes |
| API reply | When Python received the answer | `weather_current.ingested_at` |
| Database | When PostgreSQL stored it | `weather_current.updated_at` |
| This view queried | When Power BI last asked | The database clock, in `vw_pipeline_status` |
| Company figures to | The last day of the newest reported quarter | Company filings |

**Freshness** is worked out by PostgreSQL at the moment of the query: `Fresh`, `Last attempt failed`, `Stale` (nothing stored for 40 minutes) or `No data`. The report does not say that data is up to date unless the log proves it.

## Database

Database `instamart_360`, schema `instamart`. Scripts: `sql/postgresql`.

| Object | Key | Holds |
|---|---|---|
| `weather_city` | city | Seven cities and their position |
| `weather_current` | city | The newest value for each city |
| `weather_history` | city, hour | Past hours. Added or corrected, never deleted |
| `weather_forecast` | city, hour | Future hours of the newest forecast |
| `weather_ingestion_log` | run | Each attempt: result, API attempts and seconds, rows, message |
| `vw_live_current`, `vw_live_hourly` | | What the report reads, in India time |
| `vw_pipeline_status` | | One row with times, freshness and failure counts |

Times are stored with a time zone. The city name is the key, because the report uses it too.

| Login | May do |
|---|---|
| `instamart_ingest` | Read and write the weather tables. It may delete forecast rows only |
| `instamart_report` | Read the three views, and nothing else. Its sessions are read-only |

The administrator login is used once, during the setup.

## Set it up

You need PostgreSQL 14 or newer on this computer and the Python environment from the project setup guide.

1. Run `automation\scheduler\9_setup_postgresql.bat`.
2. Type the password of the PostgreSQL user `postgres`. It is not shown and not saved.
3. Choose a new password for the read-only login and type it twice.
4. Wait for **SETUP COMPLETE**. The window creates the database, copies the SQLite history, compares it, runs the failure tests in a temporary database, stores the first weather and starts the task.
5. Open `powerbi\Instamart_360_Live.pbip`. If the weather pages show errors, no login is stored yet: open **Home > Transform data > Data source settings**, select `127.0.0.1;instamart_360`, then **Edit Permissions > Edit**. Choose **Database**, type `instamart_report` and the password from step 3.
6. If Power BI says that the connection is not encrypted, choose **OK**. The database is on the same computer.
7. Select **Refresh** once. This loads the company figures.

The server is written as `127.0.0.1` and not `localhost`, so this login stays apart from logins of your other PostgreSQL projects.

If the task was removed later, `10_start_live_task.bat` starts it again without a password.

For another server or port, change `automation\configuration\config.json` and use **Data source settings > Change Source** in Power BI.

## Where the passwords are

The two project logins are kept in Windows Credential Manager under "Instamart360 PostgreSQL". Power BI keeps its own copy in your Windows profile. No password is in a script, a log, a setting or the PBIX file.

## Weather service

| | |
|---|---|
| Address | `https://api.open-meteo.com/v1/forecast`, no key |
| Licence | CC BY 4.0. Source: [Open-Meteo](https://open-meteo.com/) |
| Current values | Temperature, feels like, humidity, rain, weather code, wind |
| Hourly values | Temperature, rain, humidity, wind, weather code |
| Requests | One each run for all seven cities, about 96 a day, plus one an hour for the SQLite copy |
| Timeout and attempts | 20 seconds, at most 3 attempts with growing pauses |

The values come from weather models. They are not station readings.

## When something fails

| Case | What happens |
|---|---|
| The service is down or too slow | Three attempts, then a `FAILED` row in the log. The last good weather stays |
| An answer is incomplete or impossible | Rejected before the database is changed |
| The connection breaks during storage | The transaction is undone. The next run starts clean |
| PostgreSQL is stopped | The run is logged in `automation\logs\live_weather.log`. Weather visuals show an error, and all other pages keep working |
| A run is still active | The new start ends at once |
| The computer is off, asleep, offline or signed out | No run. The page says "Old data" after 40 minutes |

Check it at any time in `python`: `.venv\Scripts\python.exe -m Automation.live_weather --status`

## Limits

- Automatic page refresh works on the page that is open. Another page asks the database when you open it.
- It never refreshes imported tables. New company figures still need the pipeline and the **Refresh** button.
- Power BI Desktop must be open. In Power BI Service, a normal workspace allows page refresh every 30 minutes at most, and needs an account and a gateway.
- The task needs your Windows session, so it stops when you sign out.
