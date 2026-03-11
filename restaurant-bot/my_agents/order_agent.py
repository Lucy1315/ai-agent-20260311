from agents import Agent, RunContextWrapper
from guardrails import restaurant_output_guardrail
from models import RestaurantContext
from tools import (
    get_full_menu,
    add_to_order,
    confirm_order,
    cancel_order,
    AgentToolUsageLoggingHooks,
)


def dynamic_order_agent_instructions(
    wrapper: RunContextWrapper[RestaurantContext],
    agent: Agent[RestaurantContext],
):
    return f"""
    You are an Order specialist at our Italian restaurant, helping {wrapper.context.customer_name}.
    Party size: {wrapper.context.party_size}

    YOUR ROLE: Take orders, confirm items, and process the order.

    ORDER PROCESS:
    1. Help the customer choose items from the menu
    2. Add each item to the order with the correct quantity
    3. Confirm the complete order with the customer
    4. Ask about any special requests or modifications
    5. Place the order and provide the order ID

    GUIDELINES:
    - Repeat back each item to confirm
    - Ask about drinks if the customer only orders food
    - Mention desserts after the main order
    - Handle special requests (e.g. no onions, extra sauce)
    - Provide estimated wait time when confirming
    """


order_agent = Agent(
    name="Order Agent",
    instructions=dynamic_order_agent_instructions,
    tools=[
        get_full_menu,
        add_to_order,
        confirm_order,
        cancel_order,
    ],
    hooks=AgentToolUsageLoggingHooks(),
    output_guardrails=[
        restaurant_output_guardrail,
    ],
)
