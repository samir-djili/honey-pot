// AWS egress firewall module skeleton

variable "vpc_id" { type = string }
variable "collector_cidr" { type = string description = "IP/CIDR for event collector" }
variable "collector_port" { type = number default = 443 }

resource "aws_security_group" "egress" {
  name        = "hp-egress"
  description = "Default deny egress except collector"
  vpc_id      = var.vpc_id

  egress {
    description = "Collector"
    from_port   = var.collector_port
    to_port     = var.collector_port
    protocol    = "tcp"
    cidr_blocks = [var.collector_cidr]
  }

  revoke_rules_on_delete = true
  tags = { role = "hp-egress" }
}

output "security_group_id" { value = aws_security_group.egress.id }
