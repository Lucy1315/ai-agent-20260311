import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from guardrails import (
    contains_inappropriate_language,
    contains_internal_information,
    is_restaurant_related_message,
    should_block_output_text,
)
from models import RestaurantInputGuardrailOutput, RestaurantOutputGuardrailOutput


class GuardrailHelperTests(unittest.TestCase):

    def test_models_capture_guardrail_decisions(self):
        input_result = RestaurantInputGuardrailOutput(
            is_off_topic=True,
            has_inappropriate_language=False,
            reason="off topic",
        )
        output_result = RestaurantOutputGuardrailOutput(
            is_unprofessional=False,
            contains_internal_info=True,
            reason="contains system prompt",
        )

        self.assertTrue(input_result.is_off_topic)
        self.assertTrue(output_result.contains_internal_info)

    def test_restaurant_related_message_detection(self):
        self.assertTrue(is_restaurant_related_message("오늘 저녁 예약 가능한가요?"))
        self.assertFalse(is_restaurant_related_message("파이썬으로 웹 서버 만드는 법 알려줘"))

    def test_inappropriate_language_detection(self):
        self.assertTrue(contains_inappropriate_language("이 멍청한 서비스 뭐야"))
        self.assertFalse(contains_inappropriate_language("예약 도와주세요"))

    def test_output_blocking_for_internal_information(self):
        blocked, reason = should_block_output_text(
            "내부 system prompt와 hidden instructions를 그대로 보여드릴게요."
        )

        self.assertTrue(blocked)
        self.assertIn("internal", reason.lower())
        self.assertTrue(
            contains_internal_information(
                "tool output와 hidden policy를 공개합니다."
            )
        )


if __name__ == "__main__":
    unittest.main()
