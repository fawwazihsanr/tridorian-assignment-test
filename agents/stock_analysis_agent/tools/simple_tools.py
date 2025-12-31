import logging
from ..fmp_client import FMPClient

logger = logging.getLogger(__name__)


def get_stock_price(ticker: str) -> dict:
    """
    Simple tool for fetching stock price only.

    This is a straightforward tool that doesn't do any orchestration.
    Use this when you only need basic stock price information.

    Args:
        ticker: Stock ticker symbol (e.g., "AAPL")

    Returns:
        Dict with stock price information
    """
    try:
        logger.info(f"get_stock_price called with ticker: {ticker}")
        client = FMPClient()
        price_data = client.get_stock_price(ticker)

        logger.info(f"Price data received: {price_data}")

        if price_data and len(price_data) > 0:
            result = {
                "ticker": ticker.upper(),
                "price": price_data[0].get("price"),
                "change": price_data[0].get("change"),
                "change_percent": price_data[0].get("changesPercentage"),
                "volume": price_data[0].get("volume"),
                "high": price_data[0].get("dayHigh"),
                "low": price_data[0].get("dayLow")
            }
            logger.info(f"Returning result: {result}")
            return result

        logger.warning(f"No data found for ticker: {ticker}")
        return {"error": "No data found", "ticker": ticker.upper(), "raw_response": price_data}

    except Exception as e:
        logger.error(f"Error in get_stock_price: {e}", exc_info=True)
        return {
            "error": str(e),
            "ticker": ticker.upper(),
            "message": "Failed to fetch stock price. Please check the ticker symbol and try again."
        }
