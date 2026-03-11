from typing import Optional

try:
    from pydantic import BaseModel
except ModuleNotFoundError:  # pragma: no cover - test fallback
    class BaseModel:
        def __init__(self, **kwargs):
            for key, value in kwargs.items():
                setattr(self, key, value)


class RestaurantContext(BaseModel):

    customer_name: str
    party_size: int = 1
    phone: Optional[str] = None


class RestaurantInputGuardrailOutput(BaseModel):

    is_off_topic: bool
    has_inappropriate_language: bool
    reason: str


class RestaurantOutputGuardrailOutput(BaseModel):

    is_unprofessional: bool
    contains_internal_info: bool
    reason: str


class HandoffData(BaseModel):

    to_agent_name: str
    issue_type: str
    issue_description: str
    reason: str
