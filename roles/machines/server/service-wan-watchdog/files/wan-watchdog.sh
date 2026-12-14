#!/usr/bin/bash
set -eu

reboot_marker="${STATE_DIRECTORY:?}/reboot-requested"

internet_reachable() {
	local address
	for address in 1.1.1.1 8.8.8.8 2606:4700:4700::1111 2001:4860:4860::8888; do
		if ping -n -q -I wan0 -c 1 -w 2 "$address" >/dev/null 2>&1; then
			return 0
		fi
	done
	return 1
}

wan_has_carrier() {
	[[ $(ip -o link show dev wan0) == *LOWER_UP* ]]
}

if internet_reachable; then
	rm -f "$reboot_marker"
	exit 0
fi

if [[ -e $reboot_marker ]]; then
	echo "WAN still down after a watchdog reboot"
	exit 0
fi

echo "WAN probes failed. Checking again for 30 minutes."
deadline=$((SECONDS + 1800))
renewed=false
while ((SECONDS < deadline)); do
	if [[ $renewed == false ]] && wan_has_carrier && [[ -z $(ip -4 route show default dev wan0) ]]; then
		echo "WAN has carrier but no IPv4 default route. Trying DHCP renewal."
		renewed=true
		timeout 10s networkctl renew wan0 || echo "DHCP renewal command failed"
	fi

	sleep 60
	if internet_reachable; then
		echo "WAN connectivity restored"
		exit 0
	fi
done

if ! wan_has_carrier; then
	echo "WAN has no physical carrier. Trying again at the next hourly check."
	exit 0
fi

timeout 10s networkctl status wan0 --no-pager || true
ip route show dev wan0
ip -6 route show dev wan0

# Keep the reboot budget spent until a later check confirms connectivity.
touch "$reboot_marker"
sync "$STATE_DIRECTORY"
echo "WAN still unreachable after 30 minutes. Requesting reboot."
systemctl reboot
