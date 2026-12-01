#!/usr/bin/bash
set -euo pipefail

# Completed dumps are snapshotted and replicated offsite by zrepl.
location=/mnt/documents/backups/atuin
temporary=$(mktemp "$location/.atuin.XXXXXX")
trap 'rm -f "$temporary"' EXIT

podman exec -e PGPASSWORD=atuin atuin-postgres \
	pg_dump -U atuin -d atuin --clean --if-exists |
	gzip >"$temporary"

chown evan:users "$temporary"
chmod 0644 "$temporary"
mv -T "$temporary" "$location/atuin.sql.gz"
