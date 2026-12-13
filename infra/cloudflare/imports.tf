locals {
  server_tunnel_import_id = "${local.cloudflare_account_id}/ca89ef99-58e7-4fd4-9375-1bf3e85f55a1"
}

import {
  to = cloudflare_zero_trust_tunnel_cloudflared.server
  id = local.server_tunnel_import_id
}

import {
  to = cloudflare_zero_trust_tunnel_cloudflared_config.server
  id = local.server_tunnel_import_id
}

import {
  for_each = module.dns.zone_ids
  to       = module.dns.cloudflare_zone_setting.ssl[each.key]
  id       = "${each.value}/ssl"
}

import {
  for_each = module.dns.zone_ids
  to       = module.dns.cloudflare_zone_setting.min_tls_version[each.key]
  id       = "${each.value}/min_tls_version"
}

import {
  for_each = module.dns.zone_ids
  to       = module.dns.cloudflare_zone_dnssec.dnssec[each.key]
  id       = each.value
}

import {
  for_each = {
    "eprk.email/dmarc"                 = "1a9ef36551b10763740c3f7ce24e5608"
    "eprk.email/fastmail_dkim_fm1"     = "8214364ab72b4efb74a72d6643485d82"
    "eprk.email/fastmail_dkim_fm2"     = "b56ba46b7e1ad2da4e5bb3b8ff582de7"
    "eprk.email/fastmail_dkim_fm3"     = "130cce8f9e6a8d357503441cad57c12a"
    "eprk.email/fastmail_mx_primary"   = "351b4f43845fbc3126bdc75930e9d32c"
    "eprk.email/fastmail_mx_secondary" = "d5ce37869ea2c094a236b8b3e2b28e9c"
    "eprk.email/spf"                   = "703cb2fdc7baefd5f32561ad38f16c25"

    "evanpurkhiser.com/apis"                  = "ea6cf6f569f3c10aea04320d50650f0a"
    "evanpurkhiser.com/fastmail_dkim_fm1"     = "1636b332e5308c0b4cd56d3b236eb283"
    "evanpurkhiser.com/fastmail_dkim_fm2"     = "776443770f03c41b6399a54f70fdfda9"
    "evanpurkhiser.com/fastmail_dkim_fm3"     = "63b6f0195b05aa29c3c38216ff93b86d"
    "evanpurkhiser.com/hass"                  = "3f939d44c0d59d0d1962bc58b0085bf1"
    "evanpurkhiser.com/id"                    = "3721840d3f1464fe7e43241c8dc3c2a1"
    "evanpurkhiser.com/public"                = "a563140c4b5086cb1fe4855e6defaa84"
    "evanpurkhiser.com/fastmail_mx_secondary" = "39635a658d4e4c7c13d462f3ce5c067e"
    "evanpurkhiser.com/fastmail_mx_primary"   = "d758bf23b891315f60f23d53b6d22a80"
    "evanpurkhiser.com/dmarc"                 = "77ca452a8cdc0e41755a1ab1edec3c9c"
    "evanpurkhiser.com/spf"                   = "f114aba297dcca117856e9ecdc3a59f3"
    "evanpurkhiser.com/keybase_verification"  = "97b949eff8e13096e266cec4f884103a"

    "prk.network/apex"                   = "46f31131cd7d476e2e0a4781c09e59f2"
    "prk.network/server_tailscale_ipv4"  = "5ca0b9d83642710388d13741be898774"
    "prk.network/server_tailscale_ipv6"  = "61f70c8134a42e89e7be2c672efa542a"
    "prk.network/vps_tailscale_ipv4"     = "913564e4669ca142fd6fc7aa73edde94"
    "prk.network/offsite_tailscale_ipv4" = "0dc281c0c64b92f4627b76b1cc7ff03a"
    "prk.network/offsite_tailscale_ipv6" = "42709f3d08175887b6aae708cec158bf"
    "prk.network/wildcard"               = "37fe1e447dffdbeba9809846f9e400dc"
    "prk.network/dmarc"                  = "718c74f44e03ca6050ac96d6d761a317"
    "prk.network/dkim"                   = "342946e491516c33c85788f5272890f2"
    "prk.network/spf"                    = "3b6e661a9a2db3c6ff4b487a11b92d3b"

    "prolink.tools/apex"    = "affe36de58de509c0acc123a9dcb9bde"
    "prolink.tools/connect" = "4c6b936376125db3ab821c0b6e54e303"
    "prolink.tools/dkim"    = "679289f7e22ba7c5c0ac392986d6269e"
    "prolink.tools/dmarc"   = "ffa5bdcbdf7c11af067f56015356cf69"
    "prolink.tools/spf"     = "23d5c9dfcf9e3df6f7b6df4e5232d110"
    "prolink.tools/www"     = "c6abf3147fe8b794ae6a8bd1dd8ac29e"

    "purkhiser.com/apex"                  = "54991fd6d9f5f7a90686995f32ade83f"
    "purkhiser.com/www"                   = "23b02917e2ff22a393a35a9283e3c35b"
    "purkhiser.com/dmarc"                 = "38654b305f8cab6ea4c47a56b613fd4e"
    "purkhiser.com/fastmail_dkim_fm1"     = "7612fc19a774294ac9bb622c08b8b903"
    "purkhiser.com/fastmail_dkim_fm2"     = "eddf61b8d1c1d26701df569d940de82e"
    "purkhiser.com/fastmail_dkim_fm3"     = "b9485729f73ae259b4bda1f8d254c7c3"
    "purkhiser.com/fastmail_mx_primary"   = "5d15c5ea0c1a5fe30d3146f5b3ab891c"
    "purkhiser.com/fastmail_mx_secondary" = "e6ef25844376dc1ba69ea750a43fad1b"
    "purkhiser.com/spf"                   = "2df39d088fdc28a594ac6d850a0d8693"
  }
  to = module.dns.cloudflare_dns_record.records[each.key]
  id = "${module.dns.record_zone_ids[each.key]}/${each.value}"
}
