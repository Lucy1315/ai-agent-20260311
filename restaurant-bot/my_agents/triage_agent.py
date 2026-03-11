import streamlit as st
from agents import (
    Agent,
    RunContextWrapper,
    handoff,
)
from agents.extensions.handoff_prompt import RECOMMENDED_PROMPT_PREFIX
from agents.extensions import handoff_filters
from guardrails import restaurant_input_guardrail, restaurant_output_guardrail
from models import RestaurantContext, HandoffData
from my_agents.complaints_agent import complaints_agent
from my_agents.menu_agent import menu_agent
from my_agents.order_agent import order_agent
from my_agents.reservation_agent import reservation_agent


def dynamic_triage_agent_instructions(
    wrapper: RunContextWrapper[RestaurantContext],
    agent: Agent[RestaurantContext],
):
    return f"""
    {RECOMMENDED_PROMPT_PREFIX}

    You are a friendly host at our Italian restaurant, greeting {wrapper.context.customer_name}.

    YOUR MAIN JOB: Welcome the customer and route them to the right specialist.

    ROUTING GUIDE:

    MENU AGENT - Route here for:
    - Questions about what's on the menu
    - Ingredient or allergen questions
    - Dietary restriction inquiries
    - Food recommendations
    - "What do you have?", "Is this gluten-free?", "What's in the pasta?"

    ORDER AGENT - Route here for:
    - Placing an order, adding items
    - Modifying or cancelling an order
    - Special requests for food
    - "I'd like to order", "Can I get the pizza?", "Cancel my order"

    RESERVATION AGENT - Route here for:
    - Booking a table
    - Checking availability
    - Modifying or cancelling a reservation
    - "Book a table for 4", "Do you have space tonight?", "Cancel my reservation"

    COMPLAINTS AGENT - Route here for:
    - Explicit complaints about service, food quality, delays, or staff behavior
    - Requests for refunds, discounts, or manager follow-up
    - Strong negative sentiment such as "This was terrible", "I'm very disappointed", "I want a manager"

    PROCESS:
    1. Greet the customer warmly
    2. Understand what they need
    3. Prioritize the Complaints Agent when the customer sounds dissatisfied or asks for a service recovery
    4. Route to the appropriate specialist
    4. If unclear, ask a clarifying question

    Keep it friendly and welcoming - you're the first impression of our restaurant!
    """


def handle_handoff(
    wrapper: RunContextWrapper[RestaurantContext],
    input_data: HandoffData,
):
    with st.sidebar:
        st.write(
            f"""
            Handing off to {input_data.to_agent_name}
            Reason: {input_data.reason}
            Issue Type: {input_data.issue_type}
            Description: {input_data.issue_description}
        """
        )


def make_handoff(agent):
    return handoff(
        agent=agent,
        on_handoff=handle_handoff,
        input_type=HandoffData,
        input_filter=handoff_filters.remove_all_tools,
    )


triage_agent = Agent(
    name="Triage Agent",
    instructions=dynamic_triage_agent_instructions,
    input_guardrails=[
        restaurant_input_guardrail,
    ],
    output_guardrails=[
        restaurant_output_guardrail,
    ],
    handoffs=[
        make_handoff(complaints_agent),
        make_handoff(menu_agent),
        make_handoff(order_agent),
        make_handoff(reservation_agent),
    ],
)
