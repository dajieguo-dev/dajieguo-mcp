import json
import subprocess
import sys
import unittest
from pathlib import Path


def call(name, text):
    return {"jsonrpc": "2.0", "id": 42, "method": "tools/call", "params": {"name": name, "arguments": {"text": text}}}


def exchange(*messages):
    data = "".join((msg if isinstance(msg, str) else json.dumps(msg)) + "\n" for msg in messages)
    process = subprocess.run(
        [sys.executable, "-I", str(Path(__file__).with_name("server.py"))],
        input=data, capture_output=True, text=True, check=True, timeout=5,
    )
    return [json.loads(line) for line in process.stdout.splitlines()]


class TextStatsTests(unittest.TestCase):
    def test_discover_and_call(self):
        discover, tools, reply = exchange(
            {"jsonrpc": "2.0", "id": 0, "method": "server/discover"},
            {"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
            call("text_stats", "甲\nA"),
        )
        self.assertIn("2026-07-28", discover["result"]["supportedVersions"])
        self.assertEqual(tools["result"]["tools"][0]["name"], "text_stats")
        self.assertEqual(reply["id"], 42)
        self.assertEqual(json.loads(reply["result"]["content"][0]["text"]), {"code_points": 3, "utf8_bytes": 5, "lines": 2})

    def test_legacy_handshake_and_notifications(self):
        init, ping = exchange(
            {"jsonrpc": "2.0", "id": 1, "method": "initialize"},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "ping"},
        )
        self.assertEqual(init["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual(ping["result"], {})

    def test_invalid_input_does_not_stop_server(self):
        *errors, valid = exchange("{", call("other", ""), call("text_stats", 42),
                                  call("text_stats", "x" * 100001), call("text_stats", ""))
        self.assertEqual([reply["error"]["code"] for reply in errors], [-32700, -32602, -32602, -32602])
        self.assertEqual(json.loads(valid["result"]["content"][0]["text"])["lines"], 0)


if __name__ == "__main__":
    unittest.main()
