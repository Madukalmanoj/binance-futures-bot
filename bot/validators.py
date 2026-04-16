from typing import Literal, Optional

from pydantic import BaseModel, field_validator, model_validator


class OrderRequest(BaseModel):
    symbol: str
    side: Literal["BUY", "SELL"]
    order_type: Literal["MARKET", "LIMIT", "STOP_MARKET"]
    quantity: float
    price: Optional[float] = None
    stop_price: Optional[float] = None

    @field_validator("symbol", mode="before")
    @classmethod
    def validate_symbol(cls, v: str) -> str:
        v = v.strip().upper()
        if not v:
            raise ValueError("symbol cannot be empty")
        return v

    @field_validator("side", mode="before")
    @classmethod
    def validate_side(cls, v: str) -> str:
        v = v.strip().upper()
        if v not in ("BUY", "SELL"):
            raise ValueError("side must be BUY or SELL")
        return v

    @field_validator("order_type", mode="before")
    @classmethod
    def validate_order_type(cls, v: str) -> str:
        v = v.strip().upper()
        if v not in ("MARKET", "LIMIT", "STOP_MARKET"):
            raise ValueError("order_type must be MARKET, LIMIT, or STOP_MARKET")
        return v

    @field_validator("quantity")
    @classmethod
    def validate_quantity(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("quantity must be greater than 0")
        return v

    @field_validator("price")
    @classmethod
    def validate_price(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and v <= 0:
            raise ValueError("price must be greater than 0")
        return v

    @field_validator("stop_price")
    @classmethod
    def validate_stop_price(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and v <= 0:
            raise ValueError("stop_price must be greater than 0")
        return v

    @model_validator(mode="after")
    def cross_field_validation(self) -> "OrderRequest":
        if self.order_type == "LIMIT" and self.price is None:
            raise ValueError("price is required for LIMIT orders")
        if self.order_type == "STOP_MARKET" and self.stop_price is None:
            raise ValueError("stop_price is required for STOP_MARKET orders")
        if self.order_type == "MARKET" and self.price is not None:
            raise ValueError("price should not be set for MARKET orders")
        return self
