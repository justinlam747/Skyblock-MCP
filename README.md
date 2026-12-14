<h1 align="center">
  <img src="assets/SkyBlock-x-MCP.gif" alt="SkyBlock MCP" width="860">
</h1>

<p align="center">
  <a href="https://github.com/justinlam747/Skyblock-MCP/archive/refs/heads/main.zip"><img src="https://img.shields.io/badge/download-ZIP-238636?logo=github&amp;logoColor=white" alt="Download ZIP"></a>
  <a href="https://github.com/justinlam747/Skyblock-MCP/actions/workflows/test.yml"><img src="https://github.com/justinlam747/Skyblock-MCP/actions/workflows/test.yml/badge.svg?branch=main" alt="Docker setup tests"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&amp;logoColor=white" alt="Python 3.12 or newer"></a>
  <a href="https://github.com/justinlam747/Skyblock-MCP"><img src="https://img.shields.io/github/license/justinlam747/Skyblock-MCP" alt="Project license"></a>
  <a href="https://github.com/justinlam747/Skyblock-MCP/stargazers"><img src="https://img.shields.io/github/stars/justinlam747/Skyblock-MCP?style=flat" alt="GitHub stars"></a>
</p>

Give ChatGPT read-only access to one Hypixel SkyBlock account. Ask about gear, skills, Magical Power, pets, dungeons, Slayer and estimated net worth.

> With my current gear and coins, which three upgrades should I buy first?

## Before you start

Open [ChatGPT Plugins](https://chatgpt.com/plugins) on the web. Check that you can select **+ → Add custom MCP server → Tunnel**. If the option is missing, check your [workspace permissions](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt).

Have these four items ready.

| Item | Where to get it |
| --- | --- |
| Minecraft Java username | Your in-game name or UUID |
| Hypixel API key | Register a personal app in the [Hypixel Developer Dashboard](https://developer.hypixel.net/). |
| OpenAI tunnel ID | [Create a tunnel](https://platform.openai.com/settings/organization/tunnels), link your ChatGPT workspace and copy the ID starting with `tunnel_`. |
| OpenAI runtime key | [Create a restricted API key](https://platform.openai.com/settings/organization/api-keys) with only **Tunnels → Read + Use**. |

## Start the server

1. Start [Docker Desktop](https://www.docker.com/products/docker-desktop/) with Linux containers.
2. [Download the ZIP](https://github.com/justinlam747/Skyblock-MCP/archive/refs/heads/main.zip) and extract it.
3. Run the launcher from the extracted folder.
   - On **Windows**, double-click `start.cmd`.
   - On **macOS or Linux**, run `sh start.sh` in a terminal.
4. Enter the four items and wait for **Ready**. The first start can take several minutes.

You can close the terminal. Keep Docker running. The launcher saves your settings in local Docker volumes for next time.

## Connect ChatGPT

1. In [Plugins](https://chatgpt.com/plugins), choose **+ → Add custom MCP server** and name it **SkyBlock**.
2. Choose **Tunnel**, select your tunnel and set **Authentication** to **No authentication**. The tunnel controls access, so keep it private.
3. Review the warning, select **Create as a plugin** and install it.
4. Start a chat, type **@**, select **SkyBlock** and ask about your profile.

[Manage the server, export stats or troubleshoot](GUIDE.md)

Powered by [SkyCrypt](https://github.com/SkyCryptWebsite/SkyCrypt-Backend). This project is independent of Hypixel, Mojang, SkyCrypt and OpenAI.
