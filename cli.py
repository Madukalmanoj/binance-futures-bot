from typing import Annotated, Optional

import typer
from dotenv import load_dotenv
from pydantic import ValidationError

load_dotenv()

from bot import BinanceClient, OrderRequest, place_order
from bot.client import BinanceAPIError
from bot.logging_config import setup_logger

logger = setup_logger(__name__)

app = typer.Typer(no_args_is_help=True, help="Binance Futures Testnet Trading Bot")
_sub = typer.Typer()
app.add_typer(_sub, name="_internal", hidden=True)


@app.command("place-order")
def place_order_cmd(
    symbol: Annotated[str, typer.Option(help="Trading pair e.g. BTCUSDT")],
    side: Annotated[str, typer.Option(help="BUY or SELL")],
    order_type: Annotated[str, typer.Option("--order-type", help="MARKET, LIMIT, or STOP_MARKET")],
    quantity: Annotated[float, typer.Option(help="Order quantity")],
    price: Annotated[Optional[float], typer.Option(help="Limit price (required for LIMIT)")] = None,
    stop_price: Annotated[Optional[float], typer.Option("--stop-price", help="Stop price (required for STOP_MARKET)")] = None,
):
    """Place a futures order on Binance Testnet."""
    try:
        order_request = OrderRequest(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
    except ValidationError as e:
        typer.echo("\n❌ Validation Error:")
        for err in e.errors():
            field = " -> ".join(str(loc) for loc in err["loc"])
            typer.echo(f"  • {field}: {err['msg']}")
        raise typer.Exit(code=1)

    try:
        client = BinanceClient()
    except EnvironmentError as e:
        typer.echo(f"\n❌ Configuration Error: {e}")
        raise typer.Exit(code=1)

    try:
        place_order(client, order_request)
    except BinanceAPIError as e:
        typer.echo(f"\n❌ API Error: {e}")
        logger.error("API error during order placement: %s", e)
        raise typer.Exit(code=1)
    except Exception as e:
        typer.echo(f"\n❌ Unexpected error: {e}")
        logger.error("Unexpected error: %s", e, exc_info=True)
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
