// Azure egress firewall (NSG) skeleton
variable "resource_group" { type = string }
variable "location" { type = string }
variable "collector_ip" { type = string }
variable "collector_port" { type = number default = 443 }

resource "azurerm_network_security_group" "egress" {
  name                = "hp-egress-nsg"
  location            = var.location
  resource_group_name = var.resource_group

  security_rule {
    name                       = "AllowCollectorTcp"
    priority                   = 100
    direction                  = "Outbound"
    access                     = "Allow"
    protocol                   = "Tcp"
    source_port_range          = "*"
    destination_port_range     = tostring(var.collector_port)
    source_address_prefix      = "*"
    destination_address_prefix = var.collector_ip
  }

  tags = { role = "hp-egress" }
}

output "nsg_id" { value = azurerm_network_security_group.egress.id }
