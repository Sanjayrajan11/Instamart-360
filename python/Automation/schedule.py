"""Creates, shows or removes the Windows task that collects weather.

    python -m Automation.schedule create   once an hour, into SQLite and the CSV files
    python -m Automation.schedule live     every 15 minutes into PostgreSQL, and once an hour as above
    python -m Automation.schedule status | remove

Both use the same task, so there is never a second one.
The task runs only while you are signed in, needs no administrator rights and holds no password.
It starts pythonw.exe from this project's own environment. It never opens or refreshes Power BI.
"""
from __future__ import annotations

import datetime as dt
import os
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from Automation import config

TASK = "Instamart360 Hourly Weather"


def task_xml(root: Path, user: str, start: dt.datetime, minutes: int = 60) -> str:
    py = root / "python"
    e = lambda v: escape(str(v))
    live = minutes < 60
    about = f"collects weather for seven cities every {minutes} minutes and stores it in PostgreSQL" if live else "stores hourly weather for seven cities and checks the data. Runs about ten seconds"
    module = "Automation.live_weather" if live else "Automation.run_pipeline --weather-only"
    return f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo><Description>Instamart 360: {about}.</Description></RegistrationInfo>
  <Triggers><TimeTrigger><Repetition><Interval>PT{minutes}M</Interval><StopAtDurationEnd>false</StopAtDurationEnd></Repetition><StartBoundary>{start:%Y-%m-%dT%H:%M:%S}</StartBoundary><Enabled>true</Enabled></TimeTrigger></Triggers>
  <Principals><Principal id="Author"><UserId>{e(user)}</UserId><LogonType>InteractiveToken</LogonType><RunLevel>LeastPrivilege</RunLevel></Principal></Principals>
  <Settings><MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy><DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries><StopIfGoingOnBatteries>false</StopIfGoingOnBatteries><AllowHardTerminate>true</AllowHardTerminate><StartWhenAvailable>true</StartWhenAvailable><RunOnlyIfNetworkAvailable>true</RunOnlyIfNetworkAvailable><Enabled>true</Enabled><Hidden>false</Hidden><WakeToRun>false</WakeToRun><ExecutionTimeLimit>PT5M</ExecutionTimeLimit><Priority>7</Priority></Settings>
  <Actions Context="Author"><Exec><Command>{e(py / ".venv" / "Scripts" / "pythonw.exe")}</Command><Arguments>-m {module}</Arguments><WorkingDirectory>{e(py)}</WorkingDirectory></Exec></Actions>
</Task>
"""


def schtasks(*args) -> tuple[int, str]:
    r = subprocess.run(["schtasks", *args], capture_output=True, text=True, errors="replace", timeout=60)
    return r.returncode, (r.stdout + r.stderr).strip()


def main(argv=None) -> int:
    action = (argv or sys.argv[1:] or ["status"])[0]
    if os.name != "nt":
        print("This command works on Windows only."); return 1
    if action in ("create", "live"):
        now = dt.datetime.now().replace(second=0, microsecond=0)
        minutes = max(15, int(config.load()["weather"]["interval_minutes"])) if action == "live" else 60  # the source has a new value every 15 minutes
        # live: three minutes after each quarter hour. Hourly: seven minutes past the hour, after the model hour has closed
        start = now.replace(minute=3) if action == "live" else now.replace(minute=7) + dt.timedelta(hours=1)
        xml = config.LOGS / "scheduled_task.xml"
        xml.write_text(task_xml(config.ROOT.resolve(), f"{os.environ.get('USERDOMAIN', '')}\\{os.environ['USERNAME']}", start, minutes), encoding="utf-16")
        code, out = schtasks("/Create", "/TN", TASK, "/XML", str(xml), "/F")
        print(out)
        if code == 0:
            code, out = schtasks("/Run", "/TN", TASK); print(out)  # one test run now
        return code
    if action == "remove":
        code, out = schtasks("/Delete", "/TN", TASK, "/F"); print(out); return code
    code, out = schtasks("/Query", "/TN", TASK, "/V", "/FO", "LIST"); print(out); return code


if __name__ == "__main__":
    raise SystemExit(main())
