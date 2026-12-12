locals {
  cloudflare_account_id = "6e67d57c04e7e9a4672bb3622bd106e4"
}

module "dns" {
  source = "./dns"

  tunnel_targets = local.tunnel_targets
}
