variable "tunnel_targets" {
  description = "Cloudflare CNAME targets keyed by the tunnel names used in DNS records."
  type        = map(string)
}
