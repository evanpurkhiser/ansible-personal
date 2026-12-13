# Set dmarc_reporting = true to send aggregate DMARC reports to Cloudflare.
# The p=none policy requests monitoring of DMARC failures.
locals {
  dmarc_reporting_records = {
    for domain, zone in local.zones : domain => {
      dmarc = {
        name    = "_dmarc.${domain}"
        type    = "TXT"
        content = "\"v=DMARC1; p=none; rua=mailto:5fda55965f0044d8bb54de20840f9bb4@dmarc-reports.cloudflare.net\""
        comment = "CF DMARC reporting"
      }
    } if try(zone.dmarc_reporting, false)
  }
}
