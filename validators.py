import hashlib
import hmac
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from .logging_config import setup_logger

BASE_URL = "https://testnet.binancefuture.com"
logger = setup_logger("client")


class BinanceClient:
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })

    def _sign(self, params: Dict[str, Any]) -> Dict[str, Any]:
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _request(self, method: str, endpoint: str, params: Optional[Dict] = None, signed: bool = True) -> Dict:
        url = BASE_URL + endpoint
        params = params or {}

        if signed:
            params = self._sign(params)

        logger.debug(f"REQUEST  {method.upper()} {url} | params={self._safe_params(params)}")

        try:
            resp = self.session.request(method, url, params=params if method == "GET" else None,
                                        data=params if method == "POST" else None, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            logger.debug(f"RESPONSE {resp.status_code} | {data}")
            return data
        except requests.exceptions.HTTPError as e:
            try:
                err_body = e.response.json()
            except Exception:
                err_body = e.response.text
            logger.error(f"HTTP ERROR {e.response.status_code} | {err_body}")
            raise BinanceAPIError(e.response.status_code, err_body) from e
        except requests.exceptions.ConnectionError as e:
            logger.error(f"NETWORK ERROR | {e}")
            raise NetworkError(f"Cannot reach Binance Testnet: {e}") from e
        except requests.exceptions.Timeout as e:
            logger.error(f"TIMEOUT | {e}")
            raise NetworkError("Request timed out.") from e

    def _safe_params(self, params: Dict) -> Dict:
        """Strip sensitive fields from log output."""
        return {k: v for k, v in params.items() if k not in ("signature",)}

    def get_exchange_info(self) -> Dict:
        return self._request("GET", "/fapi/v1/exchangeInfo", signed=False)

    def place_order(self, symbol: str, side: str, order_type: str,
                    quantity: float, price: Optional[float] = None,
                    stop_price: Optional[float] = None) -> Dict:
        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }
        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"
        if order_type == "STOP_MARKET":
            params["stopPrice"] = stop_price

        logger.info(f"Placing {order_type} {side} order | symbol={symbol} qty={quantity}"
                    + (f" price={price}" if price else "")
                    + (f" stopPrice={stop_price}" if stop_price else ""))
        return self._request("POST", "/fapi/v1/order", params=params)


class BinanceAPIError(Exception):
    def __init__(self, status_code: int, body: Any):
        self.status_code = status_code
        self.body = body
        msg = body.get("msg", str(body)) if isinstance(body, dict) else str(body)
        super().__init__(f"[{status_code}] {msg}")


class NetworkError(Exception):
    pass
