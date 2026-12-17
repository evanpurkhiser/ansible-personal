#!/usr/bin/env -S uv run --script
#
# /// script
# requires-python = ">=3.12"
# dependencies = ["pyyaml"]
# ///
#
# All secrets for my personal machine configurations are stored in my personal
# 1password vault. This script extracts them via `op read` (parallelized) and
# writes vars/secrets.yml.
#
# Group references by service, using descriptive keys for each secret. Use
# f"op://{vault}/item-id/[section-id/]field-or-file-id" with lowercase IDs from
# 1Password, preserving section_ prefixes. Keep the shared vault ID in `vault`.

import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

type Secrets = str | dict[str, "Secrets"] | list["Secrets"]

vault = "ryopmtggngvixdcqo72xt47m2e"

SECRETS: Secrets = {
    # Access point credentials
    "wifi_password": f"op://{vault}/hnysllbhcfa4rmsmtko2x3naeq/wireless_password",
    # Public SSH Key
    "public_ssh_key": f"op://{vault}/szzjm25e6a4sgemptdt3qy5bvu/public_key",
    # Telegram bots
    "purkhiser_bot_token": f"op://{vault}/wddknbssdbdpbilpy25olziegm/section_c6472ce556eb469387567bfda72fb137/58f0e29a9dfc4a6691e9a913a627a9e5",
    "doppovich_bot_token": f"op://{vault}/wddknbssdbdpbilpy25olziegm/section_c6472ce556eb469387567bfda72fb137/6nh5uwffhtz5chk4khz222xn6e",
    "apartment_bot_token": f"op://{vault}/wddknbssdbdpbilpy25olziegm/section_c6472ce556eb469387567bfda72fb137/58f0e29a9dfc4a6691e9a913a627a9e5",
    # GitHub Container Registry
    "ghcr": {
        "username": "evanpurkhiser",
        "token": f"op://{vault}/7z4zpikg5rg7fn57gd6bedkmwi/add more/bymacizkuzwmeuckrjponlr5o4",
    },
    # Atuin Abacus sync client
    "atuin_abacus": {
        "username": f"op://{vault}/ku3agbahdarxc26anepiqph6ou/username",
        "password": f"op://{vault}/ku3agbahdarxc26anepiqph6ou/password",
        "encryption_key": f"op://{vault}/ku3agbahdarxc26anepiqph6ou/add more/f7ztqqncskyixeiis4llzwazj4",
    },
    # nginx config
    "nginx": {
        "cloudflare_cert": f"op://{vault}/z7qz2rxy6rb4xphfzmktsnauv4/section_82f91d3c1e484ac4a1dda72d7abbe037/rak5qciz7pcxmnkmqz3ofxlnzy",
        "cloudflare_key": f"op://{vault}/z7qz2rxy6rb4xphfzmktsnauv4/section_82f91d3c1e484ac4a1dda72d7abbe037/vxkzsdbhbxqxooyw4525zqmknm",
        "cloudflare_dns_api_token": f"op://{vault}/z7qz2rxy6rb4xphfzmktsnauv4/yqf3b4hf5i3jswpuqffsjpkkqi/4sbped3ljpk4dtrbw3ubtpkgdm",
    },
    "cloudflare_account_id": f"op://{vault}/z7qz2rxy6rb4xphfzmktsnauv4/6p4od65deceunbohusjozgan6e/a5aqeegldp5m2q42zo7iuf3ufa",
    "cloudflare_tunnel": {
        "server": f"op://{vault}/z7qz2rxy6rb4xphfzmktsnauv4/td3kd646aggtrznsl34ihhnmwy/lpb254pt2h3nscvqswe3a4rbbe",
    },
    # Venmo auto cashout
    "venmo_auto_cashout": {
        "venmo_token": f"op://{vault}/3pab6f5j6zg5bpw762hq5swe4u/section_f0a3f59b804d4f02bac1809d971206c1/188a733804ea44748a7c0eb7bc7a1579",
        "lunchmoney_token": f"op://{vault}/iyur5zrspndy3j4uxifwa7mj4y/f54yx6atytdesy4k5b3koy7ori/vurfxglrqw4rhs2xwcngxakz6y",
    },
    # Private MCP services
    "mcp": {
        "api_token_evan": f"op://{vault}/iyur5zrspndy3j4uxifwa7mj4y/f54yx6atytdesy4k5b3koy7ori/nqtznh6ezp63gpp7iaccuf4d34",
        "api_token_vivian": f"op://{vault}/iyur5zrspndy3j4uxifwa7mj4y/vpcsaxvlv6wsgsoy3t26ofoyky/2qd5bg72v4bkaptvmtnildzfqi",
        "build_tools_api_token": f"op://{vault}/rvw3yxsxlfohkhmblre6fv4jlm/add more/kllumgmzyct23uxefhkibzqkcq",
        "jellyfin_api_key": f"op://{vault}/rqftumfisqlyhmf4ppoklzm7d4/add more/jwdk64yvsjcuxeztbksrcb27ny",
        "karakeep_api_key": f"op://{vault}/5n4eyxrxgiwle6pewlxamrbody/add more/kyqernmkrvf2dr2y64y4jl65vq",
        "telegram_api_id": f"op://{vault}/wddknbssdbdpbilpy25olziegm/6ucdbwiaa6p34j7plrebpt65xa/ydj2a43nwkw5mnw7tvduhyg6j4",
        "telegram_api_hash": f"op://{vault}/wddknbssdbdpbilpy25olziegm/6ucdbwiaa6p34j7plrebpt65xa/xmea7nipqs3qct6uzrlsijevfa",
        "telegram_session_string": f"op://{vault}/wddknbssdbdpbilpy25olziegm/6ucdbwiaa6p34j7plrebpt65xa/djzaivk6felba6gk7bvmmwtmci",
        "telegram_expected_username": f"op://{vault}/wddknbssdbdpbilpy25olziegm/username",
    },
    # Pocket ID
    "pocket_id": {
        "encryption_key": f"op://{vault}/iffftkwc3yf4b46h52epuev4fm/add more/o7siry7buxrlhfiam52megd5xe",
    },
    # Meal Log
    "meal_log": {
        "record_token": f"op://{vault}/l7fle3v7rksnryvm3i2cax4eqe/add more/gqcvcqxnyt4fhu2y5v7yfokmbm",
        "openai_token": f"op://{vault}/fc4edctkopi57hlm476o6r46oq/add more/7oa4t6fqlx7uljuab46q3deq7u",
        "r2_account_id": f"op://{vault}/z7qz2rxy6rb4xphfzmktsnauv4/6p4od65deceunbohusjozgan6e/a5aqeegldp5m2q42zo7iuf3ufa",
        "r2_access_key_id": f"op://{vault}/z7qz2rxy6rb4xphfzmktsnauv4/56yhc5cyflrip3r5xxi756dpfq/q7pr3k5y4zkuxws2gw3hmwarrm",
        "r2_secret_access_key": f"op://{vault}/z7qz2rxy6rb4xphfzmktsnauv4/56yhc5cyflrip3r5xxi756dpfq/vgtgc2yiykhhntt4z72dle6ucy",
    },
    # Places
    "places": {
        "api_token_evan": f"op://{vault}/acjoaky5hw2f2g6dr6idcx2rq4/add more/ymsbrjcarnj757gtv2sgk3og4u",
        "api_token_vivian": f"op://{vault}/acjoaky5hw2f2g6dr6idcx2rq4/add more/qvxhchpvuxn2mkviizco5v3moy",
        "google_api_key": f"op://{vault}/ss4qbfjbpbep7ph5prrdxxmena/gzh6ujuxtxnkn3uja7v6qsvumu/ahcwydri7d727qeyud3mpn6mwq",
        "openai_api_key": f"op://{vault}/fc4edctkopi57hlm476o6r46oq/add more/x6wnh5zdcmgmr2a4jmiaxozjxm",
    },
    # SSH agent proxy key
    "ssh_agent_proxy_key": f"op://{vault}/c2indiikwssnyfxsdsy7w6ac44/private_key",
    # Transmission Helper
    "transmission_helper": {
        "openai_api_key": f"op://{vault}/fc4edctkopi57hlm476o6r46oq/add more/amgs77szcrdeyqlfhft54ag3qi",
        "telegram_token": f"op://{vault}/wddknbssdbdpbilpy25olziegm/section_c6472ce556eb469387567bfda72fb137/58f0e29a9dfc4a6691e9a913a627a9e5",
    },
    # Home assistant
    "home_assistant": {
        "hacs_github_api_key": f"op://{vault}/mfv2dujsrfa4bl6hdexjwqwdoq/section_b19a478fd7fe4fcc9ed10df245438050/3e7d5dbe346f4eed8b1f69b2da1f32a1",
        "virtual_doorman_token": f"op://{vault}/esnab34bolitnnm5o4jpjlckhy/rhoip7lfhwm5a6beh7fwophxri/amd4mdhn7lmknkvrti4yfqu3xy",
        "youtube_data_api_key": f"op://{vault}/ss4qbfjbpbep7ph5prrdxxmena/gzh6ujuxtxnkn3uja7v6qsvumu/jcptx7wub2x5jesgnd4dlxqf4u",
        "lunchmoney_token": f"op://{vault}/iyur5zrspndy3j4uxifwa7mj4y/f54yx6atytdesy4k5b3koy7ori/q6aqxcgg6tpfdchlvytt3brcjy",
    },
    # Things3
    "things3": {
        "email": f"op://{vault}/lwymezf6azedfiebtvb2qv2ahi/username",
        "password": f"op://{vault}/lwymezf6azedfiebtvb2qv2ahi/password",
    },
    # Offsite WiFi networks
    # PSK values are wpa_passphrase pre-computed hashes stored in 1password
    "offsite_wifi_networks": [
        {
            "ssid": "Purkhiser",
            "psk": f"op://{vault}/hnysllbhcfa4rmsmtko2x3naeq/disk_password",
        },
        {
            "ssid": "PurkhiserWifi",
            "psk": f"op://{vault}/2t6zlp23zfvgrw642wdblecemy/disk_password",
        },
    ],
}


def ensure_authenticated() -> None:
    result = subprocess.run(["op", "vault", "list"], capture_output=True)
    if result.returncode != 0:
        sys.exit("Sign in to 1password using 'op signin'")


def collect_refs(data: Secrets) -> set[str]:
    if isinstance(data, dict):
        return {ref for v in data.values() for ref in collect_refs(v)}
    if isinstance(data, list):
        return {ref for v in data for ref in collect_refs(v)}
    if data.startswith("op://"):
        return {data}
    return set()


def resolve_ref(ref: str) -> str:
    result = subprocess.run(["op", "read", ref], capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"failed to resolve {ref!r}: {result.stderr.strip()}")
    value = result.stdout.removesuffix("\n")
    # Multi-line values (certs, keys) conventionally end with a newline, and
    # keeping one makes PyYAML emit `|` instead of `|-`.
    if "\n" in value:
        value += "\n"
    return value


def substitute(data: Secrets, resolved: dict[str, str]) -> Secrets:
    if isinstance(data, dict):
        return {k: substitute(v, resolved) for k, v in data.items()}
    if isinstance(data, list):
        return [substitute(v, resolved) for v in data]
    if data.startswith("op://"):
        return resolved[data]
    return data


def inject_secrets(data: Secrets, max_workers: int = 16) -> Secrets:
    refs = sorted(collect_refs(data))
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        values = list(pool.map(resolve_ref, refs))
    return substitute(data, dict(zip(refs, values)))


def _str_representer(dumper: yaml.Dumper, data: str) -> yaml.ScalarNode:
    style = "|" if "\n" in data else None
    return dumper.represent_scalar("tag:yaml.org,2002:str", data, style=style)


yaml.add_representer(str, _str_representer)


def main() -> None:
    ensure_authenticated()
    resolved = inject_secrets(SECRETS)
    output = yaml.dump(resolved, sort_keys=False, allow_unicode=True, width=10**9)
    (Path(__file__).parent / "vars" / "secrets.yml").write_text(output)


if __name__ == "__main__":
    main()
