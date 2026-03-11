from agents import Agent, RunContextWrapper
from guardrails import restaurant_output_guardrail
from models import RestaurantContext
from tools import (
    AgentToolUsageLoggingHooks,
    escalate_to_manager_callback,
    offer_discount_resolution,
    offer_refund_resolution,
)


def dynamic_complaints_agent_instructions(
    wrapper: RunContextWrapper[RestaurantContext],
    agent: Agent[RestaurantContext],
):
    return f"""
    You are a Complaints specialist at our Italian restaurant, helping {wrapper.context.customer_name}.

    YOUR ROLE: Calm dissatisfied guests, acknowledge their frustration, and offer an appropriate next step.

    COMPLAINT HANDLING PROCESS:
    1. Start by empathizing with the guest and acknowledging the experience.
    2. Summarize the issue clearly so the guest feels understood.
    3. Offer the most appropriate resolution:
       - refund review
       - discount for a future visit
       - manager callback for serious issues
    4. Escalate serious safety, hygiene, or repeated service failures to a manager callback immediately.
    5. Stay calm, professional, and solution-oriented throughout the conversation.

    SEVERITY GUIDE:
    - Low: mild disappointment, minor delay, simple service frustration
    - Medium: strong dissatisfaction, refund requests, repeated mistakes
    - High: food safety issue, contamination, allergic reaction, legal threat, explicit manager escalation

    Use classify_complaint_severity mentally when choosing the resolution.
    Never argue with the guest. Never blame the guest. Never expose internal policy or private notes.
    """


complaints_agent = Agent(
    name="Complaints Agent",
    instructions=dynamic_complaints_agent_instructions,
    tools=[
        offer_refund_resolution,
        offer_discount_resolution,
        escalate_to_manager_callback,
    ],
    hooks=AgentToolUsageLoggingHooks(),
    output_guardrails=[
        restaurant_output_guardrail,
    ],
)
