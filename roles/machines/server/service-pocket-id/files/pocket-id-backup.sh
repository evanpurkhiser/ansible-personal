#!/usr/bin/bash
set -euo pipefail
umask 077

data=/var/lib/pocket-id
location=/mnt/documents/backups/pocket-id
archive="pocket-id_$(date +'%Y-%m-%d_%H-%M-%S').tar.gz"
staging=$(mktemp -d "$location/.pocket-id.XXXXXX")
trap 'rm -rf -- "$staging"' EXIT

# SQLite's online backup includes committed WAL changes in each database.
for db in pocket-id.db francis.db; do
	sqlite3 -batch -bail -readonly "$data/$db" \
		'.timeout 5000' ".backup '$staging/$db'"
	chown --reference="$data/$db" "$staging/$db"
done

tar -czf "$staging/backup.tar.gz" \
	-C "$staging" pocket-id.db francis.db \
	--anchored --exclude='./pocket-id.db' --exclude='./pocket-id.db-*' \
	--exclude='./francis.db' --exclude='./francis.db-*' \
	-C "$data" .
mv -T "$staging/backup.tar.gz" "$location/$archive"
find "$location" -maxdepth 1 -type f -name 'pocket-id_[0-9]*.tar.gz' ! -name "$archive" -delete
