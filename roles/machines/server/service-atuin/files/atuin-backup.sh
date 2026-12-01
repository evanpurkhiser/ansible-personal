#!/usr/bin/bash
set -euo pipefail

# Completed dumps are snapshotted and replicated offsite by zrepl.
location=/mnt/documents/backups/atuin
archive="atuin_$(date +'%Y-%m-%d_%H-%M-%S').sql.gz"
temporary=$(mktemp "$location/.atuin.XXXXXX")
trap 'rm -f "$temporary"' EXIT

podman exec -e PGPASSWORD=atuin atuin-postgres \
	pg_dump -U atuin -d atuin --clean --if-exists |
	gzip >"$temporary"

chown evan:users "$temporary"
chmod 0644 "$temporary"
mv -T "$temporary" "$location/$archive"
find "$location" -maxdepth 1 -type f -name 'atuin_[0-9]*.sql.gz' ! -name "$archive" -delete
