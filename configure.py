"""First run only. Each service gets its own read-only configuration volume."""

import argparse
import getpass
import os
import re
import secrets
import sys
from pathlib import Path
from uuid import UUID

import httpx

ROOT = Path("/config")
TUNNEL_ID = re.compile(r"tunnel_(?:[a-z0-9]{4}_)?[a-z0-9]{32}")
FILES = (
    "backend/hypixel",
    "backend/token",
    "bridge/player",
    "bridge/token",
    "tunnel/id",
    "tunnel/runtime",
)


def resolve(player):
    if re.fullmatch("[A-Za-z0-9_]{1,16}", player):
        try:
            response = httpx.get(
                "https://api.mojang.com/users/profiles/minecraft/" + player, timeout=12
            )
            response.raise_for_status()
            return UUID(response.json()["id"]).hex
        except (httpx.HTTPError, ValueError, KeyError):
            sys.exit(
                "Minecraft name lookup failed. Check spelling or enter the Java account UUID."
            )
    try:
        return UUID(player).hex
    except ValueError:
        sys.exit("Enter a Minecraft Java username or a UUID.")


def secret(prompt):
    value = getpass.getpass(prompt).strip()
    if not value or not value.isascii() or not value.isprintable() or " " in value:
        sys.exit("A key is missing or contains invalid characters. Run setup again.")
    return value


def save(player, hypixel, tunnel, runtime):
    token = secrets.token_hex(32)
    for relative, value in zip(
        FILES, (hypixel, token, player, token, tunnel, runtime), strict=True
    ):
        target = ROOT / relative
        temp = target.with_suffix(".tmp")
        temp.write_text(value, encoding="ascii")
        temp.chmod(0o400)
        if relative.startswith("bridge/"):
            os.chown(temp, 10001, 10001)
        temp.replace(target)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--replace", action="store_true", help="Replace the saved configuration"
    )
    args = parser.parse_args()
    if not args.replace and all((ROOT / f).is_file() for f in FILES):
        print(
            "Using saved configuration. To update it, run the start script with --replace."
        )
        return
    if not sys.stdin.isatty():
        sys.exit("Open an interactive terminal for setup.")
    os.umask(0o077)
    print("Keys stay in local Docker volumes. Anyone with Docker access can read them.")
    player = resolve(input("Minecraft Java username or UUID: ").strip())
    print("https://developer.hypixel.net/")
    hypixel = secret("Hypixel API key (hidden): ")
    print("https://platform.openai.com/settings/organization/tunnels")
    tunnel = input("OpenAI tunnel ID (tunnel_...): ").strip()
    if not TUNNEL_ID.fullmatch(tunnel):
        sys.exit("Use a tunnel ID from the Tunnels page.")
    print("https://platform.openai.com/settings/organization/api-keys")
    runtime = secret("OpenAI runtime key with Tunnels Read + Use (hidden): ")
    if not runtime.startswith("sk-") or runtime.startswith("sk-admin-"):
        sys.exit("Use a restricted OpenAI runtime key.")
    save(player, hypixel, tunnel, runtime)
    print("Configuration saved.")


if __name__ == "__main__":
    main()
