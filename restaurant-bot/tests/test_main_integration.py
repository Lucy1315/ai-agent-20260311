import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from guardrails import build_input_guardrail_message, build_output_guardrail_message


class MainIntegrationHelperTests(unittest.TestCase):

    def test_builds_input_guardrail_message_for_off_topic(self):
        message = build_input_guardrail_message(
            "Message is not related to restaurant support."
        )
        self.assertIn("레스토랑", message)

    def test_builds_input_guardrail_message_for_inappropriate_language(self):
        message = build_input_guardrail_message("Inappropriate language detected.")
        self.assertIn("표현", message)

    def test_builds_output_guardrail_message(self):
        message = build_output_guardrail_message()
        self.assertIn("다른 방식", message)


if __name__ == "__main__":
    unittest.main()
