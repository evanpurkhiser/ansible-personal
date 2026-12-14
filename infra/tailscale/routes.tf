locals {
  exit_nodes = toset(["server.tail81df.ts.net", "vps.tail81df.ts.net"])
}

data "tailscale_device" "exit_node" {
  for_each = local.exit_nodes
  name     = each.key
}

resource "tailscale_device_subnet_routes" "exit_node" {
  for_each = local.exit_nodes

  device_id = data.tailscale_device.exit_node[each.key].node_id
  routes    = ["0.0.0.0/0", "::/0"]
}
