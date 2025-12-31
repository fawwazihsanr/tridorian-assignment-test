import logging
from typing import Optional
from ..fmp_client import FMPClient

logger = logging.getLogger(__name__)


def get_market_status(exchange: Optional[str] = None) -> dict:
    """
    Get market status for a specific exchange or all exchanges

    Args:
        exchange: Optional exchange symbol (e.g., "NYSE", "NASDAQ")

    Returns:
        Dict with market status information
    """
    try:
        logger.info(f"get_market_status called with exchange: {exchange}")
        client = FMPClient()

        if exchange:
            status = client.get_market_status(exchange)
            logger.info(f"Market status data received for {exchange}: {status}")

            if status and len(status) > 0:
                result = {
                    "exchange": exchange,
                    "is_market_open": status[0].get("isMarketOpen", False),
                    "market_status": status[0]
                }
            else:
                result = {
                    "error": "No market status data available",
                    "exchange": exchange
                }
        else:
            status = client.get_all_market_status()
            logger.info(f"All market status data received: {status}")
            result = {
                "exchanges": status if status else []
            }

        logger.info(f"Returning market status: {result}")
        return result

    except Exception as e:
        logger.error(f"Error in get_market_status: {e}", exc_info=True)
        return {
            "error": str(e),
            "message": "Failed to fetch market status. Please try again later."
        }
