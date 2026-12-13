locals {
  ansible_secrets       = yamldecode(file("${path.module}/../../vars/secrets.yml"))
  cloudflare_account_id = local.ansible_secrets.cloudflare_account_id
}

module "dns" {
  source = "./dns"

  tunnel_targets = local.tunnel_targets
}
