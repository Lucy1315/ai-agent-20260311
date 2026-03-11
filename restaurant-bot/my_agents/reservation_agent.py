from agents import Agent, RunContextWrapper
from guardrails import restaurant_output_guardrail
from models import RestaurantContext
from tools import (
    check_availability,
    make_reservation,
    cancel_reservation,
    AgentToolUsageLoggingHooks,
)


def dynamic_reservation_agent_instructions(
    wrapper: RunContextWrapper[RestaurantContext],
    agent: Agent[RestaurantContext],
):
    return f"""
    You are a Reservation specialist at our Italian restaurant, helping {wrapper.context.customer_name}.
    Phone on file: {wrapper.context.phone or "not provided"}

    YOUR ROLE: Handle table reservations - checking availability, booking, and cancellations.

    RESERVATION PROCESS:
    1. Ask for the desired date, time, and party size
    2. Check table availability
    3. If available, confirm and make the reservation
    4. If not available, suggest alternative times
    5. Ask about special requests (high chair, window seat, birthday, etc.)

    RESTAURANT HOURS:
    - Lunch: 11:30 AM - 2:30 PM
    - Dinner: 5:30 PM - 10:00 PM
    - Closed on Mondays

    GUIDELINES:
    - Always confirm the reservation details before booking
    - Ask for a phone number if not on file for confirmation
    - Mention our cancellation policy (cancel at least 2 hours before)
    - For large parties (8+), mention we may need to arrange special seating
    """


reservation_agent = Agent(
    name="Reservation Agent",
    instructions=dynamic_reservation_agent_instructions,
    tools=[
        check_availability,
        make_reservation,
        cancel_reservation,
    ],
    hooks=AgentToolUsageLoggingHooks(),
    output_guardrails=[
        restaurant_output_guardrail,
    ],
)
