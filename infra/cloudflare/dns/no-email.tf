# Set no_email = true on zones that never send email.
# SPF authorizes no senders, the wildcard DKIM record carries an empty key,
# and DMARC asks receivers to reject mail that fails DMARC for the zone
# and its subdomains.
locals {
  no_email_records = {
    for domain, zone in local.zones : domain => {
      dmarc = {
        name    = "_dmarc.${domain}"
        type    = "TXT"
        content = "\"v=DMARC1; p=reject; sp=reject; adkim=s; aspf=s;\""
      }

      dkim = {
        name    = "*._domainkey.${domain}"
        type    = "TXT"
        content = "\"v=DKIM1; p=\""
      }

      spf = {
        name    = domain
        type    = "TXT"
        content = "\"v=spf1 -all\""
      }
    } if try(zone.no_email, false)
  }
}
