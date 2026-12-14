# SkyBlock MCP

Ask ChatGPT about your Hypixel SkyBlock profile. The server reads one Minecraft Java account and can compare its profiles, check your gear and Magical Power, and estimate net worth using [SkyCrypt](https://github.com/SkyCryptWebsite/SkyCrypt-Backend). It cannot trade, change your account or run game commands.

**Only Docker is required on your computer.** The launcher builds a small Python image and runs SkyCrypt, Redis and OpenAI's tunnel client from pinned images. The tunnel connects outbound. No host ports are published.

## 1. Get the four values

First check [ChatGPT Plugins](https://chatgpt.com/plugins) on the web for **+ → Add custom MCP server → Tunnel**. Availability depends on your [account and workspace permissions](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt).

| Setup prompt | Where to find it |
| --- | --- |
| Minecraft Java username or UUID | Your in-game name. Setup resolves it through Mojang once and saves the UUID. |
| Hypixel API key | [Hypixel Developer Dashboard](https://developer.hypixel.net/). Register your own personal application for ongoing use. Temporary development keys expire. |
| OpenAI tunnel ID | [Platform Tunnels](https://platform.openai.com/settings/organization/tunnels). Create a dedicated tunnel, associate it with your ChatGPT workspace and copy the ID starting with `tunnel_`. |
| OpenAI runtime API key | [Platform API keys](https://platform.openai.com/settings/organization/api-keys). Create a restricted key with **Tunnels → Read + Use**. Leave other permissions off. |

Creating a tunnel requires **Tunnels Read + Manage**. Running it and selecting it in ChatGPT requires **Read + Use**. See [OpenAI's tunnel guide](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels) and [key permissions](https://github.com/openai/tunnel-client/blob/master/docs/permissions.md#creating-keys). Keep keys out of chat, screenshots and Git.

## 2. Start it

1. Start [Docker Desktop](https://www.docker.com/products/docker-desktop/) in Linux container mode, or use Docker Engine with modern Compose on Linux. SkyCrypt uses an amd64 image. ARM machines need amd64 emulation.
2. **[Download ZIP](https://github.com/justinlam747/Skyblock-MCP/archive/refs/heads/main.zip)** and extract it. Git is optional.
3. **Windows** — double-click **`start.cmd`**. **macOS / Linux** — open a terminal in the extracted folder and run **`sh start.sh`**.
4. Enter the four values when prompted. Keys stay hidden while you type. The first start may take several minutes while SkyCrypt prepares its item cache. Wait for **Ready**.

You can close the terminal. Keep Docker and the computer running while you use the plugin. Run the same launcher again after a shutdown. It reuses your settings. If replacing an older host-based setup, stop its terminal with Ctrl+C before running this copy against the same tunnel.

## 3. Connect ChatGPT

1. In [ChatGPT Plugins](https://chatgpt.com/plugins) click **+ → Add custom MCP server**. Name it **SkyBlock**.
2. Choose **Tunnel** and select the tunnel or paste its ID. Choose **No authentication** for the MCP server. Access is controlled by the private OpenAI tunnel. Limit tunnel access and keep the plugin private.
3. Review the warning, choose **Create as a plugin**, check that the two tools below appear and install the plugin.
4. Start a chat, type **@** and select **SkyBlock**. Try the following prompt.

> Check my selected profile, purse, gear and missing accessories. Suggest three upgrades in order of priority. Tell me which stats you used and flag any missing data.

| Read-only tool | Data |
| --- | --- |
| `skyblock_overview` | Profiles, level, skills, coins, fairy souls and API visibility |
| `skyblock_details` | Gear, pets, accessories, dungeons, Slayer or estimated net worth |

Both tools default to the selected profile and accept a profile name. Detail lists return up to 35 entries per page. SkyCrypt caches stats for several minutes. A co-op bank balance may be shared. The bridge omits social links, member lists, raw item lore and bank transaction history.

## Manage the stack

Run these commands from the extracted folder. Windows users can open PowerShell there.

| Task | Command |
| --- | --- |
| Check readiness | `docker compose ps` |
| Read startup errors | `docker compose logs --tail 15 bridge tunnel` |
| Stop and keep settings | `docker compose down` |
| Start again | `docker compose up -d --wait --wait-timeout 480` |
| Change keys or player | Windows `.\start.cmd --replace` or macOS / Linux `sh start.sh --replace` |
| Export the selected profile | `docker compose exec -T bridge python server.py export > skyblock.json` |
| Erase this project's settings and cached assets | `docker compose --profile setup down -v` |

Setup stores keys in separate local Docker volumes. Docker administrators can read them. The bridge receives only the player UUID and an internal token. The tunnel client receives the OpenAI key and ID. Only the backend receives the Hypixel key. Deleting the project folder leaves Docker volumes intact. Removing volumes does not revoke keys at their providers.

### Troubleshooting

- **Tunnel missing in ChatGPT** — check the workspace association and permissions in Platform Tunnels. A Platform organization alone may be insufficient.
- **Tunnel unhealthy** — verify the ID and restricted key belong to the same authorized organization. The health check waits for a successful OpenAI poll. Check outbound HTTPS access and avoid running two clients for this tunnel.
- **Bridge exits** — check the Hypixel key, Minecraft account and SkyBlock profile. Run the launcher with `--replace` after changing credentials.
- **Stats unavailable** — review the relevant in-game SkyBlock API settings. Only enable categories you are comfortable making visible to other API users.
- **Backend still starting** — check `docker compose logs --tail 10 backend`. First startup downloads item data and renders assets. Automatic startup checks time out after eight minutes. If rendering is still progressing, check `docker compose ps` and rerun the launcher when the backend is healthy.

### Development

Run `docker compose build bridge` followed by `docker run --rm --network none skyblock-mcp-bridge:local python -m unittest -v`. The tests use synthetic data. The setup service writes configuration into Docker volumes, the bridge binds to loopback inside its container, and the tunnel shares its network namespace. Redis and the backend are reachable only on the Compose network.

This independent project is unaffiliated with Hypixel, Mojang, SkyCrypt and OpenAI. Follow the [Hypixel API policy](https://developer.hypixel.net/policies/). [SkyCrypt Backend](https://github.com/SkyCryptWebsite/SkyCrypt-Backend/tree/70bbc86d3d1bcc5b03f219f94a9c18000eb1c198) runs unmodified under its [upstream terms](https://github.com/SkyCryptWebsite/SkyCrypt-Backend/blob/70bbc86d3d1bcc5b03f219f94a9c18000eb1c198/NOTICE). All third-party images retain their respective licenses.
