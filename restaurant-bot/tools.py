import streamlit as st
from agents import function_tool, AgentHooks, Agent, Tool, RunContextWrapper
from models import RestaurantContext
from complaint_utils import (
    build_discount_offer,
    build_manager_callback_offer,
    build_refund_offer,
    classify_complaint_severity,
)
import random
from datetime import datetime, timedelta


# =============================================================================
# MENU TOOLS
# =============================================================================

MENU = {
    "appetizers": [
        {"name": "Bruschetta", "price": 9.99, "ingredients": ["tomato", "basil", "garlic", "olive oil", "bread"], "allergens": ["gluten"]},
        {"name": "Calamari Fritti", "price": 12.99, "ingredients": ["squid", "flour", "lemon", "marinara"], "allergens": ["gluten", "shellfish"]},
        {"name": "Caprese Salad", "price": 10.99, "ingredients": ["mozzarella", "tomato", "basil", "balsamic"], "allergens": ["dairy"]},
    ],
    "mains": [
        {"name": "Margherita Pizza", "price": 15.99, "ingredients": ["dough", "tomato sauce", "mozzarella", "basil"], "allergens": ["gluten", "dairy"]},
        {"name": "Grilled Salmon", "price": 22.99, "ingredients": ["salmon", "lemon butter", "asparagus", "rice"], "allergens": ["fish", "dairy"]},
        {"name": "Pasta Carbonara", "price": 17.99, "ingredients": ["spaghetti", "pancetta", "egg", "parmesan", "black pepper"], "allergens": ["gluten", "dairy", "egg"]},
        {"name": "Ribeye Steak", "price": 28.99, "ingredients": ["beef ribeye", "garlic butter", "roasted potatoes", "seasonal vegetables"], "allergens": ["dairy"]},
        {"name": "Mushroom Risotto", "price": 16.99, "ingredients": ["arborio rice", "mushrooms", "parmesan", "white wine", "onion"], "allergens": ["dairy"]},
    ],
    "desserts": [
        {"name": "Tiramisu", "price": 8.99, "ingredients": ["mascarpone", "espresso", "ladyfingers", "cocoa"], "allergens": ["gluten", "dairy", "egg"]},
        {"name": "Panna Cotta", "price": 7.99, "ingredients": ["cream", "vanilla", "berry sauce"], "allergens": ["dairy"]},
    ],
    "drinks": [
        {"name": "House Red Wine", "price": 8.99, "ingredients": ["red wine"], "allergens": []},
        {"name": "Sparkling Water", "price": 3.99, "ingredients": ["water"], "allergens": []},
        {"name": "Espresso", "price": 3.49, "ingredients": ["coffee"], "allergens": []},
    ],
}


@function_tool
def get_full_menu(context: RestaurantContext) -> str:
    """
    Show the full restaurant menu with categories, prices, and allergen info.
    """
    result = []
    for category, items in MENU.items():
        result.append(f"\n{'=' * 30}")
        result.append(f"  {category.upper()}")
        result.append(f"{'=' * 30}")
        for item in items:
            allergen_info = f" (Allergens: {', '.join(item['allergens'])})" if item["allergens"] else ""
            result.append(f"  {item['name']} - ${item['price']}{allergen_info}")
    return "\n".join(result)


@function_tool
def check_allergens(context: RestaurantContext, allergen: str) -> str:
    """
    Check which menu items contain a specific allergen.

    Args:
        allergen: The allergen to check for (e.g. gluten, dairy, shellfish, egg, fish)
    """
    safe = []
    unsafe = []
    for category, items in MENU.items():
        for item in items:
            if allergen.lower() in [a.lower() for a in item["allergens"]]:
                unsafe.append(f"  {item['name']} ({category})")
            else:
                safe.append(f"  {item['name']} ({category})")

    result = f"Items CONTAINING {allergen.upper()}:\n"
    result += "\n".join(unsafe) if unsafe else "  None"
    result += f"\n\nItems FREE of {allergen.upper()}:\n"
    result += "\n".join(safe) if safe else "  None"
    return result


@function_tool
def get_item_details(context: RestaurantContext, item_name: str) -> str:
    """
    Get detailed information about a specific menu item including ingredients and allergens.

    Args:
        item_name: Name of the menu item to look up
    """
    for category, items in MENU.items():
        for item in items:
            if item["name"].lower() == item_name.lower():
                return (
                    f"  {item['name']} (${item['price']})\n"
                    f"  Category: {category}\n"
                    f"  Ingredients: {', '.join(item['ingredients'])}\n"
                    f"  Allergens: {', '.join(item['allergens']) if item['allergens'] else 'None'}"
                )
    return f"  Menu item '{item_name}' not found. Please check the full menu."


# =============================================================================
# ORDER TOOLS
# =============================================================================


@function_tool
def add_to_order(context: RestaurantContext, item_name: str, quantity: int = 1) -> str:
    """
    Add a menu item to the customer's order.

    Args:
        item_name: Name of the menu item to add
        quantity: Number of this item to add (default 1)
    """
    for category, items in MENU.items():
        for item in items:
            if item["name"].lower() == item_name.lower():
                total = item["price"] * quantity
                return (
                    f"  Added to order:\n"
                    f"  {quantity}x {item['name']} - ${total:.2f}"
                )
    return f"  Item '{item_name}' not found on menu."


@function_tool
def confirm_order(context: RestaurantContext, order_items: str, special_requests: str = "") -> str:
    """
    Confirm and place the customer's order.

    Args:
        order_items: Summary of all ordered items
        special_requests: Any special requests or modifications
    """
    order_id = f"ORD-{random.randint(10000, 99999)}"
    wait_time = random.randint(15, 35)

    result = (
        f"  Order confirmed!\n"
        f"  Order ID: {order_id}\n"
        f"  Customer: {context.customer_name}\n"
        f"  Items: {order_items}\n"
    )
    if special_requests:
        result += f"  Special requests: {special_requests}\n"
    result += f"  Estimated wait: {wait_time} minutes"
    return result


@function_tool
def cancel_order(context: RestaurantContext, order_id: str, reason: str = "") -> str:
    """
    Cancel an existing order.

    Args:
        order_id: The order ID to cancel
        reason: Reason for cancellation
    """
    return (
        f"  Order {order_id} cancelled.\n"
        f"  Reason: {reason if reason else 'Customer request'}\n"
        f"  Refund will be processed if payment was made."
    )


# =============================================================================
# COMPLAINT TOOLS
# =============================================================================


@function_tool
def offer_refund_resolution(
    context: RestaurantContext,
    issue_summary: str = "",
) -> str:
    """
    Offer a refund review for dissatisfied guests.

    Args:
        issue_summary: Short description of the complaint
    """
    result = build_refund_offer(context.customer_name)
    if issue_summary:
        result += f" Issue noted: {issue_summary}."
    return result


@function_tool
def offer_discount_resolution(
    context: RestaurantContext,
    issue_summary: str = "",
) -> str:
    """
    Offer a goodwill discount for a future order.

    Args:
        issue_summary: Short description of the complaint
    """
    result = build_discount_offer(context.customer_name)
    if issue_summary:
        result += f" Issue noted: {issue_summary}."
    return result


@function_tool
def escalate_to_manager_callback(
    context: RestaurantContext,
    issue_summary: str,
) -> str:
    """
    Escalate a serious complaint for manager follow-up.

    Args:
        issue_summary: Short description of the complaint
    """
    severity = classify_complaint_severity(issue_summary)
    result = build_manager_callback_offer(context.customer_name)
    result += f" Complaint severity: {severity}."
    if context.phone:
        result += f" We will call the number ending in {context.phone[-4:]}."
    else:
        result += " Please share the best callback number."
    return result


# =============================================================================
# RESERVATION TOOLS
# =============================================================================


@function_tool
def check_availability(context: RestaurantContext, date: str, time: str, party_size: int) -> str:
    """
    Check table availability for a given date, time, and party size.

    Args:
        date: Desired date (e.g. '2025-07-15' or 'tomorrow')
        time: Desired time (e.g. '19:00')
        party_size: Number of guests
    """
    available = random.choice([True, True, True, False])
    if available:
        return (
            f"  Table available!\n"
            f"  Date: {date}\n"
            f"  Time: {time}\n"
            f"  Party size: {party_size}\n"
            f"  Location: Indoor seating"
        )
    else:
        alt_time_1 = "18:30"
        alt_time_2 = "20:00"
        return (
            f"  No table available at {time} on {date} for {party_size} guests.\n"
            f"  Alternative times available:\n"
            f"    - {alt_time_1}\n"
            f"    - {alt_time_2}"
        )


@function_tool
def make_reservation(context: RestaurantContext, date: str, time: str, party_size: int, special_requests: str = "") -> str:
    """
    Make a table reservation.

    Args:
        date: Reservation date
        time: Reservation time
        party_size: Number of guests
        special_requests: Any special requests (e.g. high chair, window seat)
    """
    reservation_id = f"RES-{random.randint(10000, 99999)}"

    result = (
        f"  Reservation confirmed!\n"
        f"  Reservation ID: {reservation_id}\n"
        f"  Name: {context.customer_name}\n"
        f"  Date: {date}\n"
        f"  Time: {time}\n"
        f"  Party size: {party_size}\n"
    )
    if special_requests:
        result += f"  Special requests: {special_requests}\n"
    if context.phone:
        result += f"  Confirmation sent to: {context.phone}"
    return result


@function_tool
def cancel_reservation(context: RestaurantContext, reservation_id: str) -> str:
    """
    Cancel an existing reservation.

    Args:
        reservation_id: The reservation ID to cancel
    """
    return (
        f"  Reservation {reservation_id} cancelled.\n"
        f"  Name: {context.customer_name}\n"
        f"  We hope to see you again soon!"
    )


# =============================================================================
# HOOKS
# =============================================================================


class AgentToolUsageLoggingHooks(AgentHooks):

    async def on_tool_start(
        self,
        context: RunContextWrapper[RestaurantContext],
        agent: Agent[RestaurantContext],
        tool: Tool,
    ):
        with st.sidebar:
            st.write(f"**{agent.name}** starting tool: `{tool.name}`")

    async def on_tool_end(
        self,
        context: RunContextWrapper[RestaurantContext],
        agent: Agent[RestaurantContext],
        tool: Tool,
        result: str,
    ):
        with st.sidebar:
            st.write(f"**{agent.name}** used tool: `{tool.name}`")
            st.code(result)

    async def on_start(
        self,
        context: RunContextWrapper[RestaurantContext],
        agent: Agent[RestaurantContext],
    ):
        with st.sidebar:
            st.write(f"**{agent.name}** activated")

    async def on_end(
        self,
        context: RunContextWrapper[RestaurantContext],
        agent: Agent[RestaurantContext],
        output,
    ):
        with st.sidebar:
            st.write(f"**{agent.name}** completed")
