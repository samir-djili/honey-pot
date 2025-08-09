// GCP Terraform skeleton for high-interaction honeypot VM
// Fill project / credentials externally.

terraform {
  required_version = ">= 1.6.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

provider "google" {
  project = var.project
  region  = var.region
  zone    = var.zone
}

variable "project" { type = string }
variable "region" { type = string }
variable "zone"   { type = string }
variable "vm_count" { type = number default = 1 }
variable "machine_type" { type = string default = "e2-micro" }
variable "network_name" { type = string default = "hp-network" }
variable "subnet_cidr" { type = string default = "10.60.1.0/24" }

resource "google_compute_network" "hp" {
  name                    = var.network_name
  auto_create_subnetworks = false
}

resource "google_compute_subnetwork" "hp" {
  name          = "hp-subnet"
  ip_cidr_range = var.subnet_cidr
  region        = var.region
  network       = google_compute_network.hp.id
}

resource "google_compute_firewall" "hp-ssh" {
  name    = "hp-allow-ssh"
  network = google_compute_network.hp.name

  allow {
    protocol = "tcp"
    ports    = ["22"]
  }
  direction = "INGRESS"
  source_ranges = ["0.0.0.0/0"]
}

variable "image_family" { type = string default = "ubuntu-2204-lts" }
variable "image_project" { type = string default = "ubuntu-os-cloud" }

resource "google_compute_instance" "hp" {
  count        = var.vm_count
  name         = "hp-high-${count.index}"
  machine_type = var.machine_type
  zone         = var.zone

  boot_disk {
    initialize_params {
      image = "projects/${var.image_project}/global/images/family/${var.image_family}"
    }
  }

  network_interface {
    network    = google_compute_network.hp.id
    subnetwork = google_compute_subnetwork.hp.id
    # No external IP by default (internal analysis). Uncomment to expose.
    # access_config {}
  }

  metadata = {
    user-data = file("${path.module}/../../cloud-init/high-interaction.yaml")
  }

  tags = ["hp-high"]
}

output "instance_internal_ips" {
  value = [for i in google_compute_instance.hp : i.network_interface[0].network_ip]
}
