# Runs the SSH banner server without docker for local dev
$env:SENSOR_ID="hp-ssh-dev"
python containers/ssh-banner/server.py
