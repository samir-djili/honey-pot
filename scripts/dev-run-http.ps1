# Runs the HTTP facade without docker for local dev
$env:SENSOR_ID="hp-http-dev"
python -m containers.http-facade.main
