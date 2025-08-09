# Runs the DB handshake honeypot (MySQL + Postgres) without docker for local dev
$env:SENSOR_ID="hp-db-dev"
# Override ports if needed:
# $env:HP_MYSQL_PORT="13306"
# $env:HP_PG_PORT="15432"
python containers/db-handshake/server.py
