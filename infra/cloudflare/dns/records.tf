locals {
  zones = {
    "eprk.email"        = local.eprk_email_dns
    "evanpurkhiser.com" = local.evanpurkhiser_com_dns
    "pounce.menu"       = local.pounce_menu_dns
    "prk.network"       = local.prk_network_dns
    "prolink.tools"     = local.prolink_tools_dns
    "purkhiser.com"     = local.purkhiser_com_dns
  }

  dns_records = merge([
    for zone_name, zone in local.zones : {
      for record_key, record in merge(
        try(local.fastmail_records[zone_name], {}),
        try(local.dmarc_reporting_records[zone_name], {}),
        try(local.keybase_records[zone_name], {}),
        try(local.no_email_records[zone_name], {}),
        zone.records,
      ) :
      "${zone_name}/${record_key}" => merge(record, {
        zone_id = zone.id
        tunnel  = try(record.tunnel, null)
      })
    }
  ]...)
}

resource "cloudflare_dns_record" "records" {
  for_each = local.dns_records

  zone_id  = each.value.zone_id
  name     = each.value.name
  type     = each.value.tunnel == null ? each.value.type : "CNAME"
  content  = each.value.tunnel == null ? each.value.content : var.tunnel_targets[each.value.tunnel]
  proxied  = each.value.tunnel == null ? try(each.value.proxied, false) : true
  ttl      = try(each.value.ttl, 1)
  comment  = try(each.value.comment, null)
  priority = try(each.value.priority, null)
}

output "record_zone_ids" {
  value = { for key, record in local.dns_records : key => record.zone_id }
}

output "tunnel_hostnames" {
  value = {
    for record in local.dns_records : record.tunnel => record.name...
    if record.tunnel != null
  }
}
