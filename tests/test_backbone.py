from __future__ import annotations

import os
import unittest

from harness_runtime.backbone import BackboneConfig, build_chat_payload, load_backbone_config_from_env, redact_secret


class BackboneTest(unittest.TestCase):
    def test_redact_secret(self) -> None:
        self.assertEqual(redact_secret("abcd"), "****")
        self.assertEqual(redact_secret("abcdefghijk"), "abcd...hijk")

    def test_build_chat_payload(self) -> None:
        payload = build_chat_payload(
            messages=[{"role": "user", "content": "hi"}],
            model="gpt-5.4",
            temperature=0.2,
            max_tokens=16,
        )
        self.assertEqual(payload["model"], "gpt-5.4")
        self.assertEqual(payload["messages"][0]["content"], "hi")
        self.assertEqual(payload["temperature"], 0.2)
        self.assertEqual(payload["max_tokens"], 16)

    def test_load_backbone_config_from_env(self) -> None:
        old = dict(os.environ)
        try:
            os.environ["HARNESS_OPENAI_API_KEY"] = "sk-test-1234567890"
            os.environ["HARNESS_OPENAI_BASE_URL"] = "http://127.0.0.1:8081/v1"
            os.environ["HARNESS_OPENAI_MODEL"] = "gpt-5.5"
            os.environ["HARNESS_OPENAI_TIMEOUT_S"] = "17"
            config = load_backbone_config_from_env()
            self.assertEqual(config.base_url, "http://127.0.0.1:8081/v1")
            self.assertEqual(config.model, "gpt-5.5")
            self.assertEqual(config.timeout_s, 17)
        finally:
            os.environ.clear()
            os.environ.update(old)


if __name__ == "__main__":
    unittest.main()
