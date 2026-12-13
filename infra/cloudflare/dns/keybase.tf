# Set keybase to the value after keybase-site-verification= in the record
# provided by keybase prove dns <domain>.
# The apex TXT record lets the Keybase account prove control of the domain.
locals {
  keybase_records = {
    for domain, zone in local.zones : domain => {
      keybase_verification = {
        name    = domain
        type    = "TXT"
        content = "\"keybase-site-verification=${zone.keybase}\""
        comment = "Keybase"
      }
    } if try(zone.keybase, null) != null
  }
}
