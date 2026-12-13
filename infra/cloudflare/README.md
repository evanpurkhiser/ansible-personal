# Cloudflare DNS

The `dns/` module keeps each zone's records
and settings in its `domain-<name>.tf` file.
The shared DNS resource lives in `dns/records.tf`.
TTL defaults to Cloudflare's automatic setting and records default to DNS-only.
Zones with `fastmail = true` share MX, SPF,
and DKIM definitions in `fastmail.tf`.
Zones with `dmarc_reporting = true` use the Cloudflare reporting record in
`dmarc.tf` with a monitoring policy of `p=none`.
A zone's `keybase` value generates its Keybase verification TXT record.
Zones with `no_email = true` publish a reject DMARC policy,
an empty wildcard DKIM key, and an SPF policy that authorizes no senders.

## Format and validate

Run `mise install opentofu` to install the repo's pinned OpenTofu version.
Run these commands from this directory with mise active.

```sh
tofu fmt -check -recursive
tofu init
tofu validate
```

Prek runs `tofu fmt` on changed OpenTofu files.
Track `.terraform.lock.hcl` in Git.
Local state and saved plans are ignored.

## Adopt the live records

The provider reads `CLOUDFLARE_API_TOKEN` from the environment.
Scope the token to these zones and grant DNS Read for planning or DNS Write
for changing records.

```sh
tofu plan -out=import.tfplan
```

Review the first plan before applying it.
The expected result is imports only, with zero additions, changes, or deletions.
Applying that plan records the existing objects in OpenTofu state.
The import blocks are inert once the records are tracked.

## Server tunnel

`tunnels.tf` manages the `server` tunnel.
Set `tunnel = "server"` on a DNS record to generate its proxied CNAME
and the corresponding ingress rule.
The connector sends requests to Nginx over HTTPS on loopback.

The connector token is the Server Tunnel Token field on the Cloudflare item in
1Password.
The server playbook provisions the connector with the `cloudflared` tag.
Tunnel changes require account-level permission to manage Cloudflare Tunnels.

## Records created by other services

| Records | Owner |
| --- | --- |
| `evanpurkhiser.com` and `www.evanpurkhiser.com` address records | `evanpurkhiser-website` Worker Custom Domains |
| `recovery.evanpurkhiser.com` address record | `recovery-site` Worker Custom Domain |
| `resume.evanpurkhiser.com` address record | `resume` Worker Custom Domain |
| `pounce.menu` address record | Worker Custom Domain |
| `meal-log-images.evanpurkhiser.com` CNAME | `meal-log-images` R2 custom domain |
| `_acme-challenge.prk.network` TXT records | lego certificate renewal |

Manage Worker and R2 hostnames through their Custom Domain bindings. lego
creates and removes the DNS challenge records during renewal.
