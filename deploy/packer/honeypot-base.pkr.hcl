// Packer template (skeleton) for building a hardened honeypot base image.
// NOTE: This is a non-functional placeholder until variables are filled.

variable "source_ami" { type = string }
variable "region" { type = string }
variable "instance_type" { type = string  default = "t3.micro" }

source "amazon-ebs" "honeypot" {
  region                  = var.region
  source_ami              = var.source_ami
  instance_type           = var.instance_type
  ssh_username            = "ubuntu"
  ami_name                = "honeypot-base-{{timestamp}}"
  ami_description         = "High-interaction honeypot base image"
  run_tags = { purpose = "honeypot-build" }
  tags = { role = "honeypot-base", project = "honey-pot" }
}

build {
  name    = "honeypot-base"
  sources = ["source.amazon-ebs.honeypot"]

  provisioner "shell" {
    inline = [
      "sudo apt-get update",
      "sudo apt-get -y full-upgrade",
      "sudo apt-get -y install nftables python3 curl",
      "sudo systemctl disable --now apt-daily.timer || true",
      "sudo useradd -m -s /bin/bash hpuser",
      "sudo passwd -l root",
      "echo 'PasswordAuthentication no' | sudo tee -a /etc/ssh/sshd_config",
      "sudo systemctl restart ssh || sudo systemctl restart sshd",
    ]
  }
}
