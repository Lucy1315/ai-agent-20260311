import dotenv

dotenv.load_dotenv()

import asyncio
import streamlit as st
from agents import (
    InputGuardrailTripwireTriggered,
    OutputGuardrailTripwireTriggered,
    Runner,
    SQLiteSession,
)
from guardrails import build_input_guardrail_message, build_output_guardrail_message
from models import RestaurantContext
from my_agents.triage_agent import triage_agent

st.set_page_config(page_title="Restaurant Bot", page_icon="🍝")
st.title("🍝 Restaurant Bot")

restaurant_ctx = RestaurantContext(
    customer_name="Guest",
    party_size=2,
    phone=None,
)

if "session" not in st.session_state:
    st.session_state["session"] = SQLiteSession(
        "chat-history",
        "restaurant-bot-memory.db",
    )
session = st.session_state["session"]

if "agent" not in st.session_state:
    st.session_state["agent"] = triage_agent


async def paint_history():
    messages = await session.get_items()
    for message in messages:
        if "role" in message:
            with st.chat_message(message["role"]):
                if message["role"] == "user":
                    st.write(message["content"])
                else:
                    if message["type"] == "message":
                        st.write(message["content"][0]["text"].replace("$", r"\$"))


asyncio.run(paint_history())


async def run_agent(message):

    with st.chat_message("ai"):
        text_placeholder = st.empty()
        response = ""

        st.session_state["text_placeholder"] = text_placeholder

        try:
            stream = Runner.run_streamed(
                st.session_state["agent"],
                message,
                session=session,
                context=restaurant_ctx,
            )

            async for event in stream.stream_events():
                if event.type == "raw_response_event":

                    if event.data.type == "response.output_text.delta":
                        response += event.data.delta
                        text_placeholder.write(response.replace("$", r"\$"))

                elif event.type == "agent_updated_stream_event":

                    if st.session_state["agent"].name != event.new_agent.name:

                        st.write(f"🤖 {event.new_agent.name}에게 연결합니다...")

                        st.session_state["agent"] = event.new_agent

                        text_placeholder = st.empty()

                        st.session_state["text_placeholder"] = text_placeholder
                        response = ""
        except InputGuardrailTripwireTriggered as exc:
            reason = getattr(getattr(exc, "guardrail_result", None), "reason", "")
            st.write(build_input_guardrail_message(reason))
        except OutputGuardrailTripwireTriggered:
            st.write(build_output_guardrail_message())
            st.session_state["text_placeholder"].empty()


message = st.chat_input(
    "무엇을 도와드릴까요? (메뉴, 주문, 예약)",
)

if message:
    if message:
        with st.chat_message("human"):
            st.write(message)
        asyncio.run(run_agent(message))


with st.sidebar:
    st.subheader("Restaurant Bot")
    current_agent = st.session_state.get("agent", triage_agent)
    st.write(f"Current agent: **{current_agent.name}**")
    reset = st.button("Reset conversation")
    if reset:
        st.session_state["agent"] = triage_agent
        asyncio.run(session.clear_session())
