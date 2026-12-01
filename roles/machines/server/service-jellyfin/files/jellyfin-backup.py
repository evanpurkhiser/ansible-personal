#!/usr/bin/python3

import json
import os
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import BadZipFile, ZipFile

BACKUP_DIRECTORY = Path("/mnt/documents/backups/jellyfin/archives")
BACKUP_URL = "http://127.0.0.1:8096/Backup/Create"


def create_backup() -> Path:
    options = dict(Database=True, Metadata=False, Subtitles=False, Trickplay=False)
    request = Request(
        BACKUP_URL,
        data=json.dumps(options).encode(),
        headers={
            "Authorization": f'MediaBrowser Token="{os.environ["JELLYFIN_API_KEY"]}"',
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urlopen(request, timeout=900) as response:
        return BACKUP_DIRECTORY / Path(json.load(response)["Path"]).name


def completed_archives() -> list[Path]:
    archives = {}
    for path in BACKUP_DIRECTORY.glob("jellyfin-backup-*.zip"):
        try:
            with ZipFile(path) as archive:
                archive.getinfo("manifest.json")
            archives[path] = path.stat().st_mtime_ns
        except (BadZipFile, KeyError, FileNotFoundError):
            # An in-progress dashboard backup may not have its manifest yet.
            continue

    return sorted(archives, key=archives.__getitem__, reverse=True)


def main() -> None:
    created = create_backup()
    archives = completed_archives()
    if created not in archives:
        raise RuntimeError(
            f"Jellyfin backup {created.name} is missing or incomplete on ZFS"
        )

    for archive in archives[2:]:
        archive.unlink(missing_ok=True)

    print(f"Created {created.name}")


if __name__ == "__main__":
    main()
