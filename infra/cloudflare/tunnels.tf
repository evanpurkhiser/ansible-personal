# Set tunnel = "server" on a DNS record to add a proxied CNAME and an
# ingress hostname. The public hostname identifies the origin certificate
# when cloudflared connects to Nginx over loopback.
locals {
  tunnel_targets = {
    server = "${cloudflare_zero_trust_tunnel_cloudflared.server.id}.cfargotunnel.com"
  }
}

resource "cloudflare_zero_trust_tunnel_cloudflared" "server" {
  account_id = local.cloudflare_account_id
  name       = "server"
  config_src = "cloudflare"
}

resource "cloudflare_zero_trust_tunnel_cloudflared_config" "server" {
  account_id = local.cloudflare_account_id
  tunnel_id  = cloudflare_zero_trust_tunnel_cloudflared.server.id

  config = {
    ingress = concat([
      for hostname in sort(try(module.dns.tunnel_hostnames["server"], [])) : {
        hostname = hostname
        service  = "https://127.0.0.1:443"
        origin_request = {
          origin_server_name = hostname
        }
      }
    ], [{ service = "http_status:404" }])
  }
}

output "server_tunnel_id" {
  value = cloudflare_zero_trust_tunnel_cloudflared.server.id
}
