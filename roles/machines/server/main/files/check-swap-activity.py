#!/usr/bin/python3

import json
import os
import socket
import subprocess
import time
from pathlib import Path

MIB = 1024**2
PAGING_MIB_PER_MINUTE = 64
QUIET_MINUTES_TO_REARM = 10


def paging_counters():
    return {
        fields[0]: int(fields[1])
        for line in Path("/proc/vmstat").read_text().splitlines()
        if (fields := line.split())[0] in {"pswpin", "pswpout"}
    }


def main():
    state_path = Path(os.environ["RUNTIME_DIRECTORY"]) / "sample.json"
    sample = {"time": time.monotonic(), **paging_counters()}
    try:
        previous = json.loads(state_path.read_text())
    except FileNotFoundError:
        previous = sample

    elapsed = sample["time"] - previous["time"]
    pages = sum(sample[key] - previous[key] for key in ("pswpin", "pswpout"))
    mib_per_minute = (
        pages * os.sysconf("SC_PAGE_SIZE") * 60 / (MIB * elapsed) if elapsed > 0 else 0
    )
    active = mib_per_minute >= PAGING_MIB_PER_MINUTE
    streak = previous.get("streak", 0) + 1 if active else 0
    quiet = 0 if active else previous.get("quiet", 0) + elapsed
    alerted = previous.get("alerted", False) and quiet < QUIET_MINUTES_TO_REARM * 60

    try:
        if streak >= 2 and not alerted:
            message = (
                f"{socket.gethostname()}: sustained swap activity "
                f"({mib_per_minute:.0f} MiB/min read + write over the latest interval)."
            )
            subprocess.run(
                ["/usr/local/bin/purkhiser-bot.sh", "system-notices"],
                input=message,
                text=True,
                timeout=12,
                check=True,
            )
            alerted = True
    finally:
        # Keep sampling after a delivery error so another active interval can retry.
        sample.update(streak=streak, quiet=quiet, alerted=alerted)
        temporary = state_path.with_suffix(".tmp")
        temporary.write_text(json.dumps(sample))
        temporary.replace(state_path)


if __name__ == "__main__":
    main()
