import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from complaint_utils import (
    build_discount_offer,
    build_manager_callback_offer,
    build_refund_offer,
    classify_complaint_severity,
    is_complaint_message,
)


class ComplaintUtilityTests(unittest.TestCase):

    def test_detects_complaint_messages(self):
        self.assertTrue(is_complaint_message("서비스가 너무 별로였어요. 환불 원합니다."))
        self.assertTrue(is_complaint_message("This was terrible. I want a manager callback."))
        self.assertFalse(is_complaint_message("오늘 인기 메뉴 추천해주세요."))

    def test_classifies_high_severity_complaints(self):
        severity = classify_complaint_severity(
            "음식에서 이물질이 나왔어요. 당장 매니저 연결해 주세요."
        )
        self.assertEqual(severity, "high")

    def test_builds_resolution_options(self):
        refund_offer = build_refund_offer("Guest")
        discount_offer = build_discount_offer("Guest")
        callback_offer = build_manager_callback_offer("Guest")

        self.assertIn("Guest", refund_offer)
        self.assertIn("refund", refund_offer.lower())
        self.assertIn("discount", discount_offer.lower())
        self.assertIn("manager", callback_offer.lower())


if __name__ == "__main__":
    unittest.main()
