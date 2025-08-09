// Azure Terraform skeleton for high-interaction honeypot VM
// Placeholder: fill variables/subscription details before use.

terraform {
  required_version = ">= 1.6.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.100"
    }
  }
}

provider "azurerm" {
  features {}
}

variable "location" { type = string }
variable "prefix" { type = string default = "hp" }
variable "vm_count" { type = number default = 1 }

resource "azurerm_resource_group" "hp" {
  name     = "${var.prefix}-rg"
  location = var.location
}

resource "azurerm_virtual_network" "hp" {
  name                = "${var.prefix}-vnet"
  address_space       = ["10.50.0.0/16"]
  location            = var.location
  resource_group_name = azurerm_resource_group.hp.name
}

resource "azurerm_subnet" "hp" {
  name                 = "${var.prefix}-subnet"
  resource_group_name  = azurerm_resource_group.hp.name
  virtual_network_name = azurerm_virtual_network.hp.name
  address_prefixes     = ["10.50.1.0/24"]
}

resource "azurerm_network_security_group" "hp" {
  name                = "${var.prefix}-nsg"
  location            = var.location
  resource_group_name = azurerm_resource_group.hp.name

  security_rule {
    name                       = "SSH"
    priority                   = 100
    direction                  = "Inbound"
    access                     = "Allow"
    protocol                   = "Tcp"
    source_port_range          = "*"
    destination_port_range     = "22"
    source_address_prefix      = "*"
    destination_address_prefix = "*"
  }
}

resource "azurerm_network_interface" "hp" {
  count               = var.vm_count
  name                = "${var.prefix}-nic-${count.index}"
  location            = var.location
  resource_group_name = azurerm_resource_group.hp.name

  ip_configuration {
    name                          = "internal"
    subnet_id                     = azurerm_subnet.hp.id
    private_ip_address_allocation = "Dynamic"
    public_ip_address_id          = null
  }
}

variable "admin_ssh_key" { type = string }
variable "vm_size" { type = string default = "Standard_B1s" }
variable "source_image_reference" {
  type = object({
    publisher = string
    offer     = string
    sku       = string
    version   = string
  })
  default = { publisher = "Canonical", offer = "0001-com-ubuntu-server-jammy", sku = "22_04-lts", version = "latest" }
}

resource "azurerm_linux_virtual_machine" "hp" {
  count                 = var.vm_count
  name                  = "${var.prefix}-vm-${count.index}"
  resource_group_name   = azurerm_resource_group.hp.name
  location              = var.location
  size                  = var.vm_size
  admin_username        = "hpuser"
  network_interface_ids = [element(azurerm_network_interface.hp.*.id, count.index)]
  disable_password_authentication = true

  admin_ssh_key {
    username   = "hpuser"
    public_key = var.admin_ssh_key
  }

  source_image_reference {
    publisher = var.source_image_reference.publisher
    offer     = var.source_image_reference.offer
    sku       = var.source_image_reference.sku
    version   = var.source_image_reference.version
  }

  custom_data = filebase64("${path.module}/../../cloud-init/high-interaction.yaml")

  os_disk {
    caching              = "ReadWrite"
    storage_account_type = "Standard_LRS"
    name                 = "${var.prefix}-osdisk-${count.index}"
  }

  tags = { role = "hp-high" }
}

output "private_ips" {
  value = [for n in azurerm_network_interface.hp : n.ip_configuration[0].private_ip_address]
}
