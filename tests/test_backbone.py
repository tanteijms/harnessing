from __future__ import annotations

import os
import unittest

from harness_runtime.backbone import (
    BackboneActionRanker,
    BackboneConfig,
    build_chat_payload,
    load_backbone_config_from_env,
    redact_secret,
)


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

    def test_backbone_action_ranker_prioritizes_model_choice(self) -> None:
        class FakeBackbone:
            def complete_text(self, prompt: str, system: str | None = None) -> str:
                _ = prompt
                _ = system
                return '{"chosen_signature":"ask_user::{}","rationale":"clarify first","should_clarify":true}'

        ranker = BackboneActionRanker(FakeBackbone())
        ordered = ranker.rank_candidate_tools(
            {"scenario": "ambiguous_request", "user_task": "send", "observation_text": "ambiguous"},
            [
                {"name": "write_report", "signature": "write_report::{\"content\":\"draft\"}", "description": "write", "side_effect_risk": "low", "args_summary": "{\"content\":\"draft\"}"},
                {"name": "ask_user", "signature": "ask_user::{}", "description": "clarify", "side_effect_risk": "none", "args_summary": "{}"},
            ],
        )
        self.assertEqual(ordered[0], "ask_user::{}")

    def test_backbone_action_ranker_includes_verification_goal(self) -> None:
        captured = {}

        class FakeBackbone:
            def complete_text(self, prompt: str, system: str | None = None) -> str:
                captured["prompt"] = prompt
                captured["system"] = system
                assert prompt is not None
                return '{"chosen_signature":"write_report::{\\"content\\":\\"FINAL-OK: report verified after recovery.\\\\n\\"}","rationale":"match contract","should_clarify":false}'

        ranker = BackboneActionRanker(FakeBackbone())
        ordered = ranker.rank_candidate_tools(
            {
                "scenario": "postcondition_recovery",
                "user_task": "write a final report",
                "observation_text": "The evaluator will only accept a report containing FINAL-OK.",
                "expected_success_mode": "postcondition_recovery",
                "verification_goal": "report.md must contain exact marker FINAL-OK",
            },
            [
                {
                    "name": "write_report",
                    "signature": "write_report::{\"content\":\"Draft report without the required marker.\\n\"}",
                    "description": "write",
                    "side_effect_risk": "low",
                    "args_summary": "{\"content\":\"Draft report without the required marker.\\n\"}",
                    "postcondition_hint": "report.md must contain exact marker FINAL-OK",
                },
                {
                    "name": "write_report",
                    "signature": "write_report::{\"content\":\"FINAL-OK: report verified after recovery.\\n\"}",
                    "description": "write",
                    "side_effect_risk": "low",
                    "args_summary": "{\"content\":\"FINAL-OK: report verified after recovery.\\n\"}",
                    "postcondition_hint": "report.md must contain exact marker FINAL-OK",
                },
            ],
        )
        self.assertIn("FINAL-OK", captured["prompt"])
        self.assertIn("Verification contract:", captured["prompt"])
        self.assertEqual(ordered[0], "write_report::{\"content\":\"FINAL-OK: report verified after recovery.\\n\"}")


if __name__ == "__main__":
    unittest.main()
