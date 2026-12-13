locals {
  prk_network_dns = {
    id       = "57a18bfd81be95a591ea549153635150"
    no_email = true
    records  = merge(local.prk_network_tailscale_records, local.prk_network_records)
  }

  tailscale_machines = {
    server  = ["100.124.157.144", "fd7a:115c:a1e0:ab12:4843:cd96:627c:9d90"]
    offsite = ["100.85.21.38", "fd7a:115c:a1e0::1734:1526"]
    vps     = ["100.124.251.82"]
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

locals {
  prk_network_tailscale_records = merge([
    for machine, addresses in local.tailscale_machines : {
      for family, address in zipmap(slice(["IPv4", "IPv6"], 0, length(addresses)), addresses) :
      "${machine}_tailscale_${lower(family)}" => {
        name    = "${machine}.ts.prk.network"
        type    = { IPv4 = "A", IPv6 = "AAAA" }[family]
        content = address
        comment = "Tailscale ${family} for ${machine}"
      }
    }
  ]...)
}
