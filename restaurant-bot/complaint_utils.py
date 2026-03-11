COMPLAINT_TERMS = {
    "complaint",
    "refund",
    "manager",
    "discount",
    "terrible",
    "awful",
    "bad service",
    "disappointed",
    "unhappy",
    "angry",
    "worst",
    "환불",
    "매니저",
    "할인",
    "불만",
    "불만족",
    "최악",
    "화가",
    "실망",
    "서비스 별로",
}

HIGH_SEVERITY_TERMS = {
    "foreign object",
    "food poisoning",
    "unsafe",
    "allergic reaction",
    "chargeback",
    "lawyer",
    "contamination",
    "이물질",
    "식중독",
    "알레르기 반응",
    "위생",
    "고소",
}


def normalize_text(text: str) -> str:
    return " ".join(text.lower().split())


def is_complaint_message(text: str) -> bool:
    normalized = normalize_text(text)
    return any(term in normalized for term in COMPLAINT_TERMS)


def classify_complaint_severity(text: str) -> str:
    normalized = normalize_text(text)
    if any(term in normalized for term in HIGH_SEVERITY_TERMS):
        return "high"
    if is_complaint_message(normalized):
        return "medium"
    return "low"


def build_refund_offer(customer_name: str) -> str:
    return (
        f"{customer_name}, thank you for sharing this with us. "
        "I can help start a refund review right away and make sure your concern is documented clearly."
    )


def build_discount_offer(customer_name: str) -> str:
    return (
        f"{customer_name}, I understand why this experience was frustrating. "
        "I can offer a discount on a future order while we work to make this right."
    )


def build_manager_callback_offer(customer_name: str) -> str:
    return (
        f"{customer_name}, I am sorry this happened. "
        "I can arrange a manager callback so a senior team member follows up with you directly."
    )
