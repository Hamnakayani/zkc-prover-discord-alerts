
import json
import os
import time
from datetime import datetime, timezone

import requests

PROVERS = {
    "ZKC Prover 1": "0x53aafec0a6b5c781b4430046c1ce49d655d74faa",
    "ZKC Prover 2": "0x34a2df023b535c1bd79a791b259adea947f603e3",
    "ZKC Prover 3": "0x11973257c9210d852084f7b97f672080c1dbbb53",
}

STATE_PATH = os.environ.get("STATE_PATH", "/data/state.json")


def env_required(name: str) -> str:
    v = os.environ.get(name, "").strip()
    if not v:
        raise RuntimeError(f"Missing required env var: {name}")
    return v


def load_state() -> dict:
    try:
        with open(STATE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_state(state: dict) -> None:
    os.makedirs(os.path.dirname(STATE_PATH), exist_ok=True)
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def human_age(seconds: int) -> str:
    if seconds < 60:
        return f"{seconds} seconds"
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes} minutes"
    hours = minutes // 60
    if hours < 24:
        return f"{hours} hours"
    days = hours // 24
    return f"{days} days"


def discord_post(webhook_url: str, content: str) -> None:
    r = requests.post(webhook_url, json={"content": content}, timeout=20)
    if r.status_code >= 300:
        raise RuntimeError(f"Discord webhook failed: {r.status_code} {r.text}")


def get_latest_tx(api_url: str, api_key: str, chainid: str, address: str) -> dict | None:
    params = {
        "chainid": chainid,  # Base mainnet = 8453
        "module": "account",
        "action": "txlist",
        "address": address,
        "startblock": 0,
        "endblock": 9999999999,
        "page": 1,
        "offset": 1,
        "sort": "desc",
        "apikey": api_key,
    }
    r = requests.get(api_url, params=params, timeout=20)
    r.raise_for_status()
    data = r.json()
    result = data.get("result")
    if not result or not isinstance(result, list):
        return None
    return result[0]


def main():
    webhook_url = env_required("DISCORD_WEBHOOK_URL")
    api_key = env_required("ETHERSCAN_API_KEY")

    chainid = os.environ.get("CHAIN_ID", "8453").strip()
    api_url = os.environ.get("ETHERSCAN_API_URL", "https://api.etherscan.io/v2/api").strip()

    poll_seconds = int(os.environ.get("POLL_INTERVAL_SECONDS", "60").strip())
    mode = os.environ.get("MODE", "on_change").strip().lower()  # on_change | always

    state = load_state()  # { address: {"hash": "..."} }

    while True:
        try:
            for name, address in PROVERS.items():
                latest = get_latest_tx(api_url, api_key, chainid, address)
                if not latest:
                    continue

                tx_hash = latest.get("hash", "")
                ts = int(latest.get("timeStamp", "0") or "0")
                now = int(datetime.now(timezone.utc).timestamp())
                age = max(0, now - ts)

                last_hash = (state.get(address, {}) or {}).get("hash", "")
                should_post = (mode == "always") or (tx_hash and tx_hash != last_hash)

                if should_post:
                    msg = (
                        f"**{name}**\n"
                        f"Time since last order: **{human_age(age)}**\n"
                        f"Latest tx: `{tx_hash}`"
                    )
                    discord_post(webhook_url, msg)
                    state[address] = {"hash": tx_hash, "last_posted_at": now}
                    save_state(state)

        except Exception as e:
            # Send an error to Discord to help debugging
            try:
                discord_post(webhook_url, f"⚠️ Error in prover watcher: `{e}`")
            except Exception:
                pass

        time.sleep(poll_seconds)


if __name__ == "__main__":
    main()
