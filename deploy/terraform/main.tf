// Terraform skeleton for provisioning high-interaction honeypot VMs (AWS example).
// Not functional until variables/credentials provided.

terraform {
  required_version = ">= 1.6.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.region
}

variable "region" { type = string }
variable "ami_id" { type = string }
variable "instance_count" { type = number default = 1 }
variable "instance_type" { type = string default = "t3.micro" }
variable "vpc_subnet_id" { type = string }
variable "vpc_id" { type = string }
variable "collector_cidr" { type = string }
variable "collector_port" { type = number default = 443 }

module "egress" {
  source          = "./modules/egress_firewall"
  vpc_id          = var.vpc_id
  collector_cidr  = var.collector_cidr
  collector_port  = var.collector_port
}

resource "aws_security_group" "hp_sg" {
  name        = "hp-high-sg"
  description = "Security group for high-interaction honeypot"
  vpc_id      = var.vpc_id

  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  egress {
    description = "Collector"
    from_port   = var.collector_port
    to_port     = var.collector_port
    protocol    = "tcp"
    cidr_blocks = [var.collector_cidr]
  }
  tags = { role = "hp-high" }
}

resource "aws_instance" "hp_vm" {
  count         = var.instance_count
  ami           = var.ami_id
  instance_type = var.instance_type
  subnet_id     = var.vpc_subnet_id
  vpc_security_group_ids = [aws_security_group.hp_sg.id, module.egress.security_group_id]
  user_data              = file("${path.module}/../cloud-init/high-interaction.yaml")

  tags = {
    Name = "hp-high-${count.index}"
    role = "hp-high"
  }
}

output "honeypot_ips" {
  value = [for i in aws_instance.hp_vm : i.public_ip]
}
