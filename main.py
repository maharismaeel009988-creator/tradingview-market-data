
import os
import json
import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    "TradingView Market Data",
    stateless_http=True,
    json_response=True
)

API_URL = "https://api.twelvedata.com"


def get_market_data(endpoint: str, params: dict) -> str:
    api_key = os.getenv("TWELVE_DATA_API_KEY")

    if not api_key:
        return json.dumps({"error": "Market data API key is not configured."})

    params["apikey"] = api_key

    try:
        response = httpx.get(
            f"{API_URL}/{endpoint}",
            params=params,
            timeout=20
        )
        response.raise_for_status()
        data = response.json()

        if "status" in data and data["status"] == "error":
            return json.dumps({"error": data.get("message", "API error")})

        return json.dumps(data)

    except Exception as error:
        return json.dumps({"error": str(error)})


@mcp.tool()
def get_quote(symbol: str) -> str:
    """Get the latest available quote for a stock, forex pair, or cryptocurrency."""
    return get_market_data("quote", {"symbol": symbol})


@mcp.tool()
def get_price_history(
    symbol: str,
    interval: str = "1day",
    outputsize: int = 30
) -> str:
    """Get historical market prices for technical analysis."""
    allowed = [
        "1min", "5min", "15min", "30min",
        "1h", "4h", "1day", "1week", "1month"
    ]

    if interval not in allowed:
        return json.dumps({"error": "Unsupported interval."})

    outputsize = max(1, min(outputsize, 5000))

    return get_market_data(
        "time_series",
        {
            "symbol": symbol,
            "interval": interval,
            "outputsize": outputsize
        }
    )


app = mcp.streamable_http_app()
