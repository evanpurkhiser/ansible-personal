locals {
  prolink_tools_dns = {
    id       = "3600b549727e33da7454f32ec9be1031"
    no_email = true
    records  = local.prolink_tools_records
  }

  prolink_tools_records = {
    apex = {
      name    = "prolink.tools"
      type    = "CNAME"
      content = "prolink-tools-marketing.pages.dev"
      proxied = true
    }

    connect = {
      name    = "connect.prolink.tools"
      type    = "CNAME"
      content = "prolink-connect.pages.dev"
      proxied = true
    }

    www = {
      name    = "www.prolink.tools"
      type    = "CNAME"
      content = "prolink.tools"
      proxied = true
    }
  }
}
