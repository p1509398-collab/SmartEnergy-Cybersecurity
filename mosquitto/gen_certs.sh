#!/usr/bin/env bash
set -e
mkdir -p certs
cd certs

# CA
openssl genrsa -out ca.key 2048
openssl req -x509 -new -nodes -key ca.key -sha256 -days 3650 -out ca.crt -subj "/C=UA/ST=Kyiv/L=Kyiv/O=SmartEnergyDemo/OU=Dev/CN=SmartEnergy-CA"

# Server
openssl genrsa -out server.key 2048
openssl req -new -key server.key -out server.csr -subj "/C=UA/ST=Kyiv/L=Kyiv/O=SmartEnergyDemo/OU=Dev/CN=mosquitto"
openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out server.crt -days 365 -sha256

# Client
openssl genrsa -out client.key 2048
openssl req -new -key client.key -out client.csr -subj "/C=UA/ST=Kyiv/L=Kyiv/O=SmartEnergyDemo/OU=Dev/CN=sensor-client"
openssl x509 -req -in client.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out client.crt -days 365 -sha256

echo "Certificates generated in $(pwd)"
