locals {
  evanpurkhiser_com_dns = {
    id              = "1d66727642b64b475615449cad958348"
    fastmail        = true
    dmarc_reporting = true
    keybase         = "ZsPm75q4bJZXoDClgmRJ-v2z3gbjhOyKUqczEj8AiBc"
    records         = local.evanpurkhiser_com_records
  }

  evanpurkhiser_com_records = {
    apis = {
      name    = "apis.evanpurkhiser.com"
      tunnel  = "server"
      comment = "General API endpoints for personal tools"
    }

    hass = {
      name    = "hass.evanpurkhiser.com"
      tunnel  = "server"
      comment = "Home Assistant"
    }

    id = {
      name    = "id.evanpurkhiser.com"
      tunnel  = "server"
      comment = "Pocket ID identity provider"
    }

    public = {
      name    = "public.evanpurkhiser.com"
      tunnel  = "server"
      comment = "waitress file server interface"
    }
  }
}
