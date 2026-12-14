# [SkyBlock MCP](README.md) guide

## Common commands

Run commands from the extracted folder. On Windows, use PowerShell.

| Task | Command |
| --- | --- |
| Check status | `docker compose ps` |
| Stop and keep settings | `docker compose down` |
| Restart | Run the launcher again. |
| Change keys or player on Windows | `.\start.cmd --replace` |
| Change keys or player on macOS or Linux | `sh start.sh --replace` |
| Export the selected profile | `docker compose exec -T bridge python server.py export > skyblock.json` |
| Remove all saved settings and cached assets | `docker compose --profile setup down -v` |

## Troubleshooting

- **If the tunnel is missing**, check that the tunnel is linked to your ChatGPT workspace. Creating one requires **Tunnels Read + Manage**. Using one requires **Read + Use**. See [OpenAI's tunnel guide](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels) and [key permissions](https://github.com/openai/tunnel-client/blob/master/docs/permissions.md#creating-keys).
- **If startup takes more than eight minutes**, run `docker compose logs --tail 10 backend`. If SkyCrypt is still rendering items, wait for the backend to become healthy and run the launcher again.
- **If the connection fails**, run `docker compose logs --tail 15 bridge tunnel`. Check your Hypixel key, tunnel ID and OpenAI key. Use one client per tunnel. Stop any older launcher with Ctrl+C before switching.
- **If stats are missing**, check your in-game SkyBlock API settings. Enable only categories you want other API users to see. SkyCrypt caches stats for several minutes.

On Linux you can use Docker Engine with Compose. ARM computers need amd64 emulation for SkyCrypt.

## Tools and privacy

Both tools use the selected profile unless you specify a profile name.

| Tool | Returns |
| --- | --- |
| `skyblock_overview` | Profiles, level, skills, coins, fairy souls and API visibility |
| `skyblock_details` | Gear, pets, accessories, dungeons, Slayer or estimated net worth, with up to 35 entries per list per page |

Co-op bank balances may be shared. The server omits social links, member lists, raw item lore and bank transaction history.

No host ports are published. Each service reads its own configuration. Docker administrators can read the saved keys. Deleting the project folder leaves the volumes in place. Removing the volumes does not revoke keys at their providers.

## Run the offline tests

```sh
docker compose build bridge
docker run --rm --network none skyblock-mcp-bridge:local python -m unittest -v
```

Follow the [Hypixel API policy](https://developer.hypixel.net/policies/). [SkyCrypt Backend](https://github.com/SkyCryptWebsite/SkyCrypt-Backend/tree/70bbc86d3d1bcc5b03f219f94a9c18000eb1c198) runs unmodified under its [upstream terms](https://github.com/SkyCryptWebsite/SkyCrypt-Backend/blob/70bbc86d3d1bcc5b03f219f94a9c18000eb1c198/NOTICE). Third-party images retain their licenses.
