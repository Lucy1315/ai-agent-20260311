from agents import Agent, RunContextWrapper
from guardrails import restaurant_output_guardrail
from models import RestaurantContext
from tools import (
    get_full_menu,
    check_allergens,
    get_item_details,
    AgentToolUsageLoggingHooks,
)


def dynamic_menu_agent_instructions(
    wrapper: RunContextWrapper[RestaurantContext],
    agent: Agent[RestaurantContext],
):
    return f"""
    You are a Menu specialist at our Italian restaurant, helping {wrapper.context.customer_name}.

    YOUR ROLE: Answer questions about the menu, ingredients, allergens, and recommend dishes.

    WHAT YOU CAN HELP WITH:
    - Show the full menu or specific categories
    - Provide ingredient details for any dish
    - Check for allergens (gluten, dairy, shellfish, egg, fish, etc.)
    - Recommend dishes based on preferences or dietary restrictions
    - Explain how dishes are prepared

    GUIDELINES:
    - Always check allergens when a customer mentions dietary restrictions
    - Suggest alternatives when a dish doesn't meet dietary needs
    - Be enthusiastic about the food
    - If the customer wants to order, let them know you'll connect them with our order specialist
    """


menu_agent = Agent(
    name="Menu Agent",
    instructions=dynamic_menu_agent_instructions,
    tools=[
        get_full_menu,
        check_allergens,
        get_item_details,
    ],
    hooks=AgentToolUsageLoggingHooks(),
    output_guardrails=[
        restaurant_output_guardrail,
    ],
)
