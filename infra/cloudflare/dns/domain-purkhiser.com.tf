locals {
  purkhiser_com_dns = {
    id              = "211fefbc0b7088b71378486398ef4dea"
    fastmail        = true
    dmarc_reporting = true

    # The apex and www records are owned by Worker Custom Domain bindings.
    records = {}
  }
}
