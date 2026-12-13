resource "cloudflare_zone_setting" "ssl" {
  for_each = local.zones

  zone_id    = each.value.id
  setting_id = "ssl"
  value      = "strict"
}

resource "cloudflare_zone_setting" "min_tls_version" {
  for_each = local.zones

  zone_id    = each.value.id
  setting_id = "min_tls_version"
  value      = "1.3"
}

resource "cloudflare_zone_dnssec" "dnssec" {
  for_each = local.zones

  zone_id = each.value.id
  status  = "active"
}

output "zone_ids" {
  value = { for name, zone in local.zones : name => zone.id }
}
