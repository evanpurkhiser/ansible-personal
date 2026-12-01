#!/usr/bin/python3

import json
import os
from datetime import datetime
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


def main() -> None:
    created = create_backup()
    try:
        with ZipFile(created) as archive:
            archive.getinfo("manifest.json")
    except (BadZipFile, KeyError, FileNotFoundError) as error:
        raise RuntimeError(
            f"Jellyfin backup {created.name} is missing or incomplete on ZFS"
        ) from error

    # The scheduled filename keeps dashboard-created archives outside pruning.
    timestamp = datetime.strptime(created.name, "jellyfin-backup-%Y%m%d%H%M%S.zip")
    current = created.with_name(f"jellyfin_{timestamp:%Y-%m-%d_%H-%M-%S}.zip")
    created.replace(current)
    for archive in BACKUP_DIRECTORY.glob("jellyfin_[0-9]*.zip"):
        if archive != current:
            archive.unlink(missing_ok=True)

    print(f"Created {current.name}")


if __name__ == "__main__":
    main()
