locals {
  prk_network_dns = {
    id       = "57a18bfd81be95a591ea549153635150"
    no_email = true
    records  = merge(local.prk_network_tailscale_records, local.prk_network_records)
  }

  prk_network_records = {
    apex = {
      name    = "prk.network"
      type    = "CNAME"
      content = "server.ts.prk.network"
      comment = "Zone apex routes to the home server via Tailscale"
    }

    wildcard = {
      name    = "*.prk.network"
      type    = "CNAME"
      content = "server.ts.prk.network"
      comment = "Default Tailnet services on the home server"
    }
  }
}

data "tailscale_devices" "servers" {
  filter {
    name   = "tags"
    values = ["tag:server"]
  }
}

locals {
  tailscale_addresses = flatten([
    for device in data.tailscale_devices.servers.devices : [
      for address in device.addresses : {
        hostname = device.hostname
        address  = address
        family   = strcontains(address, ":") ? "IPv6" : "IPv4"
      }
    ]
  ])

  prk_network_tailscale_records = {
    for entry in local.tailscale_addresses :
    "${entry.hostname}_tailscale_${lower(entry.family)}" => {
      name    = "${entry.hostname}.ts.prk.network"
      type    = { IPv4 = "A", IPv6 = "AAAA" }[entry.family]
      content = entry.address
      comment = "Tailscale ${entry.family} for ${entry.hostname}"
    }
  }
}
