import hashlib
import hmac
import os
import time
from urllib.parse import urlencode

import requests

from .logging_config import setup_logger

logger = setup_logger(__name__)


class BinanceAPIError(Exception):
    def __init__(self, message: str, status_code: int = None, error_code: int = None):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(str(self))

    def __str__(self) -> str:
        return f"[HTTP {self.status_code}] Binance Error {self.error_code}: {self.message}"


class BinanceClient:
    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self):
        self.api_key = os.getenv("BINANCE_API_KEY")
        self.api_secret = os.getenv("BINANCE_API_SECRET")

        if not self.api_key:
            raise EnvironmentError(
                "BINANCE_API_KEY is missing. Please set it in your .env file."
            )
        if not self.api_secret:
            raise EnvironmentError(
                "BINANCE_API_SECRET is missing. Please set it in your .env file."
            )

    def _sign(self, params: dict) -> dict:
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            key=self.api_secret.encode("utf-8"),
            msg=query_string.encode("utf-8"),
            digestmod=hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _headers(self) -> dict:
        return {"X-MBX-APIKEY": self.api_key}

    def _handle_response(self, response: requests.Response) -> dict:
        if response.status_code != 200:
            try:
                body = response.json()
                msg = body.get("msg", "Unknown error")
                code = body.get("code", None)
            except Exception:
                msg = response.text
                code = None
            raise BinanceAPIError(
                message=msg,
                status_code=response.status_code,
                error_code=code,
            )
        return response.json()

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float = None,
        stop_price: float = None,
    ) -> dict:
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            params["timeInForce"] = "GTC"
            params["price"] = price

        if order_type == "STOP_MARKET":
            params["stopPrice"] = stop_price

        params = self._sign(params)

        log_params = {k: v for k, v in params.items() if k != "signature"}
        logger.debug("POST /fapi/v1/order | params: %s", log_params)

        try:
            response = requests.post(
                f"{self.BASE_URL}/fapi/v1/order",
                params=params,
                headers=self._headers(),
                timeout=10,
            )
        except requests.exceptions.Timeout:
            raise BinanceAPIError("Request timed out after 10 seconds.")
        except requests.exceptions.ConnectionError:
            raise BinanceAPIError("Connection error. Check your internet connection.")
        except requests.exceptions.RequestException as e:
            raise BinanceAPIError(f"Request failed: {e}")

        result = self._handle_response(response)
        logger.debug("Response: %s", result)
        return result

    def get_account_info(self) -> dict:
        params = self._sign({})

        try:
            response = requests.get(
                f"{self.BASE_URL}/fapi/v2/account",
                params=params,
                headers=self._headers(),
                timeout=10,
            )
        except requests.exceptions.Timeout:
            raise BinanceAPIError("Request timed out after 10 seconds.")
        except requests.exceptions.ConnectionError:
            raise BinanceAPIError("Connection error. Check your internet connection.")
        except requests.exceptions.RequestException as e:
            raise BinanceAPIError(f"Request failed: {e}")

        return self._handle_response(response)
