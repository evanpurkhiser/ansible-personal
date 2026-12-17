#!/usr/bin/python3
import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from enum import StrEnum, auto
from math import ceil
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

SYSTEMD = "org.freedesktop.systemd1"
MANAGER = (SYSTEMD, "/org/freedesktop/systemd1", f"{SYSTEMD}.Manager")
CURL_OPTIONS = ("--disable", "--fail", "--silent", "--show-error", "--max-time", "2")
WEEKDAYS = ("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat")
MINUTE_US = 60_000_000

# systemd normalizes aliases and validates ranges before exposing TimersCalendar.
FIELD = r"(?:\*|\d{1,2}(?:,\d{1,2})*)"
CALENDAR = re.compile(
    rf"(?:(\w{{3}}) )?\*-({FIELD})-({FIELD}) ({FIELD}):({FIELD}):00(?: (\S+))?",
    re.ASCII,
)


class Phase(StrEnum):
    START = auto()
    FINISH = auto()


@dataclass(frozen=True)
class CronSchedule:
    expression: str
    timezone: str


def busctl(*args: str) -> list[Any]:
    output = subprocess.check_output(
        ["/usr/bin/busctl", "--system", "--json=short", *args], text=True, timeout=1
    )
    return [json.loads(line)["data"] for line in output.splitlines()]


def properties(unit: str, interface: str, *names: str) -> list[Any]:
    [[path]] = busctl("call", *MANAGER, "GetUnit", "s", unit)
    return busctl("get-property", SYSTEMD, path, f"{SYSTEMD}.{interface}", *names)


def cron_schedule(calendar: str) -> CronSchedule:
    if not (match := CALENDAR.fullmatch(calendar)):
        raise ValueError(f"cannot express OnCalendar={calendar} as five-field cron")

    weekday, month, day, hour, minute, timezone = match.groups()

    # Cron uses OR for restricted month days and weekdays. Systemd requires both.
    if weekday and (weekday not in WEEKDAYS or day != "*"):
        raise ValueError(f"cannot express OnCalendar={calendar} as five-field cron")

    day_of_week = WEEKDAYS.index(weekday) if weekday else "*"
    expression = f"{minute} {hour} {day} {month} {day_of_week}"

    if not timezone:
        localtime = Path("/etc/localtime").resolve(strict=True)
        timezone = str(localtime.relative_to("/usr/share/zoneinfo"))
    ZoneInfo(timezone)
    return CronSchedule(re.sub(r"\b0+(?=\d)", "", expression), timezone)


def monitor_config(service: str) -> dict[str, object]:
    [triggers] = properties(service, "Unit", "TriggeredBy")
    timers = [name for name in triggers if name.endswith(".timer")]
    if len(timers) != 1:
        raise ValueError(f"expected one timer for {service}, found {timers}")

    calendars, relative, accuracy, delay, offset = properties(
        timers[0],
        "Timer",
        "TimersCalendar",
        "TimersMonotonic",
        "AccuracyUSec",
        "RandomizedDelayUSec",
        "RandomizedOffsetUSec",
    )

    match calendars, relative:
        case [["OnCalendar", calendar, _]], []:
            schedule = cron_schedule(calendar)
        case _:
            raise ValueError(f"expected a single calendar schedule for {timers[0]}")

    config: dict[str, object] = {
        "schedule": {"type": "crontab", "value": schedule.expression},
        "timezone": schedule.timezone,
    }
    if delay or offset:
        config["checkin_margin"] = ceil((accuracy + delay + offset) / MINUTE_US)
    return config


def build_checkin(phase: Phase, service: str) -> dict[str, object] | None:
    if phase is Phase.FINISH:
        result = os.environ["SERVICE_RESULT"]
        if result == "exec-condition":
            return None
        return {"status": "ok" if result == "success" else "error"}

    try:
        return {"status": "in_progress", "monitor_config": monitor_config(service)}
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        print(f"Skipping schedule update for {service}: {error}", file=sys.stderr)
        return {"status": "in_progress"}


def monitor_endpoint(dsn: str, service: str) -> str:
    url = urlsplit(dsn)
    prefix, _, project = url.path.rstrip("/").rpartition("/")
    if (
        url.scheme != "https"
        or not url.hostname
        or not url.username
        or not project.isdecimal()
    ):
        raise ValueError("invalid Sentry monitor DSN")

    host = url.netloc.rsplit("@", 1)[-1]
    slug = service.removesuffix(".service")
    return f"https://{host}{prefix}/api/{project}/cron/{slug}/{url.username}/"


def main() -> None:
    parser = argparse.ArgumentParser(description="Report a systemd job to Sentry.")
    parser.add_argument("phase", type=Phase, choices=list(Phase))
    parser.add_argument("service", help="Full systemd service unit name")
    parser.add_argument("dsn", help="Sentry project DSN")
    args = parser.parse_args()

    checkin = build_checkin(args.phase, args.service)
    if checkin is None:
        return

    payload = {
        "check_in_id": os.environ["INVOCATION_ID"],
        "environment": "production",
        **checkin,
    }
    endpoint = monitor_endpoint(args.dsn, args.service)
    curl = ("curl", *CURL_OPTIONS, "--output", os.devnull)
    os.execl("/usr/bin/curl", *curl, "--json", json.dumps(payload), endpoint)


if __name__ == "__main__":
    main()
