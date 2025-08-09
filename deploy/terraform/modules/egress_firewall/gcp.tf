// GCP egress firewall skeleton (using firewall rules)
variable "network" { type = string }
variable "collector_ip" { type = string }
variable "collector_port" { type = number default = 443 }

resource "google_compute_firewall" "egress_collector" {
  name    = "hp-egress-collector"
  network = var.network
  direction = "EGRESS"

  allow {
    protocol = "tcp"
    ports    = [tostring(var.collector_port)]
  }

  destination_ranges = [var.collector_ip]
  priority = 1000
}

// Implicit default deny (requires organization policy / additional config outside scope)

output "firewall_name" { value = google_compute_firewall.egress_collector.name }
