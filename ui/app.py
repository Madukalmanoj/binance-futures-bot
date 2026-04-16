import sys
import os

# Allow imports from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from dotenv import load_dotenv
from pydantic import ValidationError

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

from bot import BinanceClient, OrderRequest, place_order as _place_order
from bot.client import BinanceAPIError
from bot.logging_config import setup_logger
from ui.components import (
    render_account_info,
    render_error,
    render_header,
    render_order_form,
    render_success,
)

logger = setup_logger("ui")

render_header()

# Sidebar: account info
with st.sidebar:
    st.header("⚙️ Account")
    if st.button("🔄 Refresh Account Info", use_container_width=True):
        try:
            client = BinanceClient()
            info = client.get_account_info()
            st.session_state["account_info"] = info
        except EnvironmentError as e:
            st.error(str(e))
        except BinanceAPIError as e:
            st.error(str(e))

    if "account_info" in st.session_state:
        render_account_info(st.session_state["account_info"])
    else:
        st.info("Click 'Refresh' to load account data.")

    st.divider()
    st.caption("🔒 Testnet only — no real funds at risk")

# Main: order form
st.subheader("Place an Order")
form_data = render_order_form()

if form_data.get("submitted"):
    try:
        order_request = OrderRequest(
            symbol=form_data["symbol"],
            side=form_data["side"],
            order_type=form_data["order_type"],
            quantity=form_data["quantity"],
            price=form_data["price"],
            stop_price=form_data["stop_price"],
        )
    except ValidationError as e:
        for err in e.errors():
            field = " -> ".join(str(loc) for loc in err["loc"])
            render_error(f"{field}: {err['msg']}")
        st.stop()

    try:
        client = BinanceClient()
    except EnvironmentError as e:
        render_error(str(e))
        st.stop()

    with st.spinner("Placing order..."):
        try:
            # Capture stdout from place_order (it prints to console)
            response = client.place_order(
                symbol=order_request.symbol,
                side=order_request.side,
                order_type=order_request.order_type,
                quantity=order_request.quantity,
                price=order_request.price,
                stop_price=order_request.stop_price,
            )
            logger.info(
                "UI order placed | ID: %s | Status: %s",
                response.get("orderId"),
                response.get("status"),
            )
            render_success(response)
        except BinanceAPIError as e:
            render_error(str(e))
            logger.error("UI order failed: %s", e)
        except Exception as e:
            render_error(f"Unexpected error: {e}")
            logger.error("Unexpected UI error: %s", e, exc_info=True)

# Order history in session
if "order_history" not in st.session_state:
    st.session_state["order_history"] = []

if form_data.get("submitted") and "response" in dir():
    st.session_state["order_history"].insert(0, response)

if st.session_state["order_history"]:
    st.divider()
    st.subheader("Order History (this session)")
    for i, r in enumerate(st.session_state["order_history"][:10]):
        with st.expander(f"Order #{r.get('orderId')} — {r.get('symbol')} {r.get('side')} {r.get('type')}"):
            st.json(r)
