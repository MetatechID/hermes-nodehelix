"""Offline tests. Run from the repository root with a Hermes checkout on PYTHONPATH:

    PYTHONPATH=/path/to/hermes-agent python3 -m unittest discover -s tests
"""

import importlib.util
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from providers import get_provider_profile

SPEC = importlib.util.spec_from_file_location("nodehelix_plugin", Path(__file__).parents[1] / "__init__.py")
plugin = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(plugin)


class ModelsServer:
    """A local /models endpoint that records the Authorization header."""

    def __init__(self, ids, status=200):
        seen = self.seen = []
        body = json.dumps({"object": "list", "data": [{"id": i, "object": "model"} for i in ids]}).encode()

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                seen.append((self.path, self.headers.get("Authorization")))
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}/v1"

    def __enter__(self):
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *exc):
        self.server.shutdown()
        self.server.server_close()


class NodeHelixProviderTest(unittest.TestCase):
    def test_registers_under_its_name(self):
        profile = get_provider_profile("nodehelix")
        self.assertIs(profile, plugin.nodehelix)
        self.assertEqual(profile.base_url, "https://nodehelix.io/api/v1")
        self.assertEqual(profile.env_vars[0], "NODEHELIX_API_KEY")

    def test_picker_leaves_out_media_and_unknown_models(self):
        ids = ["seedance-2.5", "glm-5.4", "seedream-5.5", "deepseek-v4.1-flash", "something-new"]
        with ModelsServer(ids) as server:
            models = plugin.nodehelix.fetch_models(api_key="nh_sk_test", base_url=server.url)
        self.assertEqual(models, ["deepseek-v4.1-flash", "glm-5.4"])
        self.assertEqual(server.seen, [("/v1/models", "Bearer nh_sk_test")])

    def test_failed_or_useless_catalog_falls_back(self):
        with ModelsServer([], status=500) as server:
            self.assertIsNone(plugin.nodehelix.fetch_models(base_url=server.url))
        with ModelsServer(["seedance-2.5"]) as server:
            self.assertIsNone(plugin.nodehelix.fetch_models(base_url=server.url))
        self.assertEqual(plugin.nodehelix.fallback_models, tuple(plugin.MODELS))

    def test_metadata_and_output_limit(self):
        self.assertEqual(plugin.nodehelix.get_model_context_length("seed-2.0-code"), 262_144)
        self.assertIsNone(plugin.nodehelix.get_model_context_length("something-new"))
        self.assertEqual(plugin.nodehelix.get_max_tokens("deepseek-v4.1-flash"), 32_768)
        self.assertIn(plugin.nodehelix.default_aux_model, plugin.MODELS)
        self.assertEqual(set(plugin.nodehelix.model_capabilities), set(plugin.MODELS))
        self.assertTrue(all(c["supports_tools"] for c in plugin.nodehelix.model_capabilities.values()))


if __name__ == "__main__":
    unittest.main()
