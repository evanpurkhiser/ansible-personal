# Set fastmail = true on zones that use Fastmail for email.
# MX routes incoming mail to Fastmail. SPF authorizes Fastmail senders,
# and the DKIM CNAMEs point to Fastmail's signing keys.
locals {
  fastmail_records = {
    for domain, zone in local.zones : domain => merge(
      {
        fastmail_mx_primary = {
          name     = domain
          type     = "MX"
          content  = "us1-smtp.messagingengine.com"
          priority = 10
          comment  = "Fastmail"
        }
        fastmail_mx_secondary = {
          name     = domain
          type     = "MX"
          content  = "us2-smtp.messagingengine.com"
          priority = 20
          comment  = "Fastmail"
        }
        spf = {
          name    = domain
          type    = "TXT"
          content = "\"v=spf1 include:spf.messagingengine.com ?all\""
          comment = "Fastmail"
        }
      },
      {
        for selector in ["fm1", "fm2", "fm3"] : "fastmail_dkim_${selector}" => {
          name    = "${selector}._domainkey.${domain}"
          type    = "CNAME"
          content = "${selector}.${domain}.dkim.fmhosted.com"
          comment = "Fastmail"
        }
      }
    ) if try(zone.fastmail, false)
  }
}
