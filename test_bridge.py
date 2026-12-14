"""Exercise the actual MCP transport on loopback. Never contact Hypixel."""

import asyncio
import socket
import tempfile
from pathlib import Path
from unittest import IsolatedAsyncioTestCase, TestCase
from unittest.mock import patch

import uvicorn
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

import configure
import server

PID = "12345678-1234-1234-1234-123456789012"
PLAYER = "abcdef0123456789abcdef0123456789"
STATS = {
    "uuid": PLAYER,
    "username": "Example",
    "profile_id": PID,
    "profile_cute_name": "Test",
    "members": [{"username": "PRIVATE"}],
    "social": {"discord": "PRIVATE"},
    "bank": None,
    "apiSettings": {"inventory": True, "skills": True},
    "skills": {"skills": {"combat": {"level": 12}}},
}
ITEM = {"display_name": "§cTest item", "lore": ["PRIVATE"]}
COMBINED = {
    "gear": {"armor": {"armor": [ITEM]}},
    "pets": {"pets": [ITEM]},
    "accessories": {"magicalPower": {"total": 100}, "missing": [ITEM] * 37},
    "dungeons": {"level": {"level": 5}},
    "slayers": {"totalSlayerExp": 10},
}
SECTIONS = ["gear", "pets", "accessories", "dungeons", "slayer", "networth"]


async def fake(path):
    assert path.split("/")[1] == PLAYER
    return {
        "stats": STATS,
        "combined": COMBINED,
        "networth": {"normal": {"networth": 100}},
    }[path.split("/")[0]]


class ConfigTests(TestCase):
    def test_tunnel_id(self):
        self.assertTrue(configure.TUNNEL_ID.fullmatch("tunnel_" + "a" * 32))
        self.assertTrue(configure.TUNNEL_ID.fullmatch("tunnel_ab12_" + "0" * 32))
        self.assertIsNone(configure.TUNNEL_ID.fullmatch("tunnel_example"))

    def test_uuid_and_invalid_name(self):
        self.assertEqual(configure.resolve(PLAYER), PLAYER)
        with self.assertRaises(SystemExit):
            configure.resolve("../another-player")

    def test_separate_config_and_rotation(self):
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(configure, "ROOT", Path(directory)),
        ):
            root = Path(directory)
            for service in ["bridge", "backend", "tunnel"]:
                (root / service).mkdir()
            with patch.object(configure.os, "chown", create=True):
                configure.save(
                    PLAYER, "hypixel-example", "tunnel_example", "runtime-example"
                )
                token = (root / "bridge/token").read_text()
                self.assertEqual(token, (root / "backend/token").read_text())
                self.assertEqual(
                    (root / "backend/hypixel").read_text(), "hypixel-example"
                )
                self.assertEqual(
                    (root / "tunnel/runtime").read_text(), "runtime-example"
                )
                self.assertEqual(
                    {x.name for x in (root / "bridge").iterdir()}, {"player", "token"}
                )
                configure.save(PLAYER, "new-hypixel", "tunnel_example", "new-runtime")
                self.assertNotEqual((root / "bridge/token").read_text(), token)
                self.assertEqual((root / "tunnel/runtime").read_text(), "new-runtime")


class BridgeTests(IsolatedAsyncioTestCase):
    def setUp(self):
        self.enterContext(patch.object(server, "player_id", return_value=PLAYER))

    async def test_over_http(self):
        sock = socket.socket()
        sock.bind(("127.0.0.1", 0))
        url = f"http://127.0.0.1:{sock.getsockname()[1]}/mcp"
        app = uvicorn.Server(
            uvicorn.Config(server.mcp.streamable_http_app(), log_level="error")
        )
        task = asyncio.create_task(app.serve(sockets=[sock]))
        try:
            async with asyncio.timeout(10):
                while not app.started:
                    await asyncio.sleep(0.05)
            with patch.object(server, "get", fake):
                async with (
                    streamable_http_client(url) as (reader, writer, _),
                    ClientSession(reader, writer) as client,
                ):
                    await client.initialize()
                    tools = (await client.list_tools()).tools
                    self.assertEqual(len(tools), 2)
                    self.assertTrue(all(t.annotations.readOnlyHint for t in tools))
                    overview = await client.call_tool("skyblock_overview", {})
                    self.assertFalse(overview.isError)
                    self.assertEqual(
                        overview.structuredContent["overview"]["player"], "Example"
                    )
                    self.assertEqual(
                        overview.structuredContent["overview"]["skills"]["combat"][
                            "level"
                        ],
                        12,
                    )
                    self.assertNotIn("PRIVATE", str(overview))
                    for section in SECTIONS:
                        result = await client.call_tool(
                            "skyblock_details", {"section": section}
                        )
                        self.assertFalse(result.isError, result)
                        self.assertNotIn("PRIVATE", str(result))
                        self.assertTrue(result.structuredContent[section])
                    page = await client.call_tool(
                        "skyblock_details", {"section": "accessories", "page": 2}
                    )
                    self.assertEqual(
                        len(page.structuredContent["accessories"]["missing"]), 2
                    )
                    for arg in [
                        {"section": "url"},
                        {"section": "pets", "profile": "../somebody"},
                    ]:
                        self.assertTrue(
                            (await client.call_tool("skyblock_details", arg)).isError
                        )
        finally:
            app.should_exit = True
            await task
            sock.close()

    async def test_hidden_and_wrong_account(self):
        with patch.object(
            server,
            "get",
            return_value={
                **STATS,
                "apiSettings": {"inventory": False, "skills": False},
            },
        ) as get:
            data = await server.read("", ["gear", "accessories"])
            self.assertEqual(get.await_count, 1)
            self.assertIn("unavailable", data["gear"])
            self.assertIsNone(data["overview"]["bank"])
            self.assertNotIn("combat", str(data))
        with (
            patch.object(server, "get", return_value={**STATS, "uuid": "wrong"}),
            self.assertRaises(ValueError),
        ):
            await server.read()

    async def test_export(self):
        with patch.object(server, "get", side_effect=fake) as get:
            data = await server.read("Test", SECTIONS, partial=True)
            self.assertEqual(data["slayer"]["totalSlayerExp"], 10)
            self.assertEqual(get.await_count, 3)
            self.assertEqual(data["networth"]["normal"]["networth"], 100)
            self.assertNotIn("PRIVATE", str(data))
