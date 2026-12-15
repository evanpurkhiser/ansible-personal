#!/usr/bin/bash
set -euo pipefail
umask 077

data=/var/lib/pocket-id
location=${POCKET_ID_BACKUP_PATH:?}
archive="pocket-id_$(date +'%Y-%m-%d_%H-%M-%S').tar.gz"
staging=$(mktemp -d "$location/.pocket-id.XXXXXX")
trap 'rm -rf -- "$staging"' EXIT

# The online backup includes committed WAL changes while Pocket ID is running.
(
	cd -- "$staging"
	sqlite3 -batch -bail -readonly "$data/pocket-id.db" \
		'.timeout 5000' '.backup pocket-id.db'
)

tar -czf "$staging/backup.tar.gz" \
	-C "$staging" pocket-id.db \
	--anchored --exclude='./pocket-id.db' --exclude='./pocket-id.db-*' \
	-C "$data" .
mv -T "$staging/backup.tar.gz" "$location/$archive"
find "$location" -maxdepth 1 -type f -name 'pocket-id_[0-9]*.tar.gz' ! -name "$archive" -delete
