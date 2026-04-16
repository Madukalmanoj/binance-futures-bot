from .client import BinanceAPIError, BinanceClient
from .logging_config import setup_logger
from .validators import OrderRequest

logger = setup_logger(__name__)


def _print_request_summary(order: OrderRequest) -> None:
    width = 32
    lines = [
        f"  Symbol    : {order.symbol}",
        f"  Side      : {order.side}",
        f"  Type      : {order.order_type}",
        f"  Quantity  : {order.quantity}",
    ]
    if order.price is not None:
        lines.append(f"  Price     : {order.price:.2f}")
    if order.stop_price is not None:
        lines.append(f"  Stop Price: {order.stop_price:.2f}")

    inner = width - 2
    print("╔" + "═" * inner + "╗")
    title = "ORDER REQUEST SUMMARY"
    print("║" + title.center(inner) + "║")
    print("╠" + "═" * inner + "╣")
    for line in lines:
        print("║" + line.ljust(inner) + "║")
    print("╚" + "═" * inner + "╝")


def _print_order_response(resp: dict) -> None:
    order_id = resp.get("orderId", "N/A")
    status = resp.get("status", "N/A")
    exec_qty = float(resp.get("executedQty", 0))
    avg_price = float(resp.get("avgPrice", 0))

    print("\n✅ Order Placed Successfully!")
    print("┌" + "─" * 35 + "┐")
    print(f"│  Order ID     : {str(order_id):<18} │")
    print(f"│  Status       : {status:<18} │")
    print(f"│  Executed Qty : {exec_qty:<18.3f} │")
    print(f"│  Avg Price    : {avg_price:<18.2f} │")
    print("└" + "─" * 35 + "┘\n")


def place_order(client: BinanceClient, order: OrderRequest) -> dict:
    _print_request_summary(order)

    logger.info(
        "Placing %s %s order for %s %s",
        order.order_type,
        order.side,
        order.quantity,
        order.symbol,
    )

    try:
        response = client.place_order(
            symbol=order.symbol,
            side=order.side,
            order_type=order.order_type,
            quantity=order.quantity,
            price=order.price,
            stop_price=order.stop_price,
        )
    except BinanceAPIError as e:
        print(f"\n❌ Order Failed: {e}")
        logger.error("Order failed: %s", e)
        raise

    _print_order_response(response)
    logger.info(
        "Order placed | ID: %s | Status: %s",
        response.get("orderId"),
        response.get("status"),
    )

    return response
