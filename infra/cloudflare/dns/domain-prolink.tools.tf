locals {
  prolink_tools_dns = {
    id       = "3600b549727e33da7454f32ec9be1031"
    no_email = true

    # The apex, www, and connect records are owned by Worker Custom Domain bindings.
    records = {}
  }
}
