import streamlit as st


def render_header():
    st.set_page_config(
        page_title="Binance Futures Testnet Bot",
        page_icon="📈",
        layout="centered",
    )
    st.title("📈 Binance Futures Testnet Bot")
    st.caption("USDT-M Futures · Testnet Only · Not for real trading")
    st.divider()


def render_order_form() -> dict:
    """Renders the order form and returns form values on submit."""
    with st.form("order_form"):
        col1, col2 = st.columns(2)

        with col1:
            symbol = st.text_input("Symbol", value="BTCUSDT", placeholder="e.g. BTCUSDT")
            order_type = st.selectbox("Order Type", ["MARKET", "LIMIT", "STOP_MARKET"])
            quantity = st.number_input("Quantity", min_value=0.0001, value=0.001, step=0.001, format="%.4f")

        with col2:
            side = st.selectbox("Side", ["BUY", "SELL"])
            price = st.number_input(
                "Limit Price (LIMIT only)",
                min_value=0.0,
                value=0.0,
                step=100.0,
                format="%.2f",
                help="Required for LIMIT orders",
            )
            stop_price = st.number_input(
                "Stop Price (STOP_MARKET only)",
                min_value=0.0,
                value=0.0,
                step=100.0,
                format="%.2f",
                help="Required for STOP_MARKET orders",
            )

        submitted = st.form_submit_button("🚀 Place Order", use_container_width=True, type="primary")

    if submitted:
        return {
            "symbol": symbol,
            "side": side,
            "order_type": order_type,
            "quantity": quantity,
            "price": price if price > 0 else None,
            "stop_price": stop_price if stop_price > 0 else None,
            "submitted": True,
        }
    return {"submitted": False}


def render_success(response: dict):
    st.success("✅ Order Placed Successfully!")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Order ID", response.get("orderId", "N/A"))
        st.metric("Status", response.get("status", "N/A"))
    with col2:
        st.metric("Executed Qty", f"{float(response.get('executedQty', 0)):.4f}")
        st.metric("Avg Price", f"{float(response.get('avgPrice', 0)):.2f}")

    with st.expander("Full API Response"):
        st.json(response)


def render_error(message: str):
    st.error(f"❌ {message}")


def render_account_info(info: dict):
    st.subheader("Account Overview")
    col1, col2, col3 = st.columns(3)

    total_balance = float(info.get("totalWalletBalance", 0))
    available = float(info.get("availableBalance", 0))
    unrealized_pnl = float(info.get("totalUnrealizedProfit", 0))

    with col1:
        st.metric("Wallet Balance", f"${total_balance:.2f} USDT")
    with col2:
        st.metric("Available Balance", f"${available:.2f} USDT")
    with col3:
        pnl_delta = f"{unrealized_pnl:+.2f}"
        st.metric("Unrealized PnL", f"${unrealized_pnl:.2f}", delta=pnl_delta)

    positions = [p for p in info.get("positions", []) if float(p.get("positionAmt", 0)) != 0]
    if positions:
        st.subheader("Open Positions")
        rows = []
        for p in positions:
            rows.append({
                "Symbol": p.get("symbol"),
                "Size": float(p.get("positionAmt", 0)),
                "Entry Price": float(p.get("entryPrice", 0)),
                "Unrealized PnL": float(p.get("unrealizedProfit", 0)),
                "Leverage": p.get("leverage"),
            })
        st.dataframe(rows, use_container_width=True)
    else:
        st.info("No open positions.")
