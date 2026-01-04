# ZKC Prover Discord Alerts

Dockerized Python application that monitors the latest on-chain activity for three ZKC Prover addresses on **Base mainnet** and sends periodic alerts to a Discord channel showing how long ago the last order occurred.

---

## What It Does

- Fetches the **latest transaction** for each ZKC Prover address
- Calculates **time since last order**
- Sends formatted alerts to Discord via webhook
- Runs continuously using Docker

---

## Monitored Addresses

- ZKC Prover 1: `0x53aafec0a6b5c781b4430046c1ce49d655d74faa`
- ZKC Prover 2: `0x34a2df023b535c1bd79a791b259adea947f603e3`
- ZKC Prover 3: `0x11973257c9210d852084f7b97f672080c1dbbb53`

---

## Requirements

- Docker & Docker Compose
- Discord Webhook URL
- Etherscan API Key (Etherscan V2, Base chain)

---

## Setup & Run

```bash
git clone https://github.com/Hamnakayani/zkc-prover-discord-alerts.git
cd zkc-prover-discord-alerts
cp .env.example .env
docker compose up -d --build
