#!/usr/bin/bash
set -euo pipefail
umask 077

# Completed dumps are snapshotted and replicated offsite by zrepl.
location=/mnt/documents/backups/places
temporary=$(mktemp "$location/.places.XXXXXX")
trap 'rm -f "$temporary"' EXIT

podman exec places-postgres pg_dump -U places -d places --format=custom >"$temporary"
mv -T "$temporary" "$location/places.dump"
