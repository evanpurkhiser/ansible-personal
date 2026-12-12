locals {
  purkhiser_com_dns = {
    id              = "211fefbc0b7088b71378486398ef4dea"
    fastmail        = true
    dmarc_reporting = true
    records         = local.purkhiser_com_records
  }

  purkhiser_com_records = {
    apex = {
      name    = "purkhiser.com"
      type    = "CNAME"
      content = "purkhiser-electronics.pages.dev"
      proxied = true
    }

    www = {
      name    = "www.purkhiser.com"
      type    = "CNAME"
      content = "purkhiser.com"
      proxied = true
    }
  }
}
