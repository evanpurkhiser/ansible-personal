#!/usr/bin/bash
set -euo pipefail
umask 077

service=container-karakeep.service
location=${KARAKEEP_BACKUP_PATH:?}
archive="karakeep_$(date +'%Y-%m-%d_%H-%M-%S').tar.gz"
temporary=$(mktemp "$location/.karakeep.XXXXXX")
restart=false

cleanup() {
	rm -f "$temporary"
	if "$restart"; then
		systemctl start "$service"
	fi
}
trap cleanup EXIT
trap 'exit 1' INT TERM

systemctl is-active --quiet "$service"
restart=true
systemctl stop "$service"

# Capture SQLite and assets together. Karakeep can rebuild the search index.
tar -czf "$temporary" -C / etc/karakeep var/lib/karakeep/data
systemctl start "$service"
restart=false

mv -T "$temporary" "$location/$archive"
find "$location" -maxdepth 1 -type f -name 'karakeep_[0-9]*.tar.gz' ! -name "$archive" -delete
