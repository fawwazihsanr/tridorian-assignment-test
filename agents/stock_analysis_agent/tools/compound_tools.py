import asyncio
import logging
from ..fmp_client import FMPClient

logger = logging.getLogger(__name__)


async def analyze_stock_competitors(ticker: str) -> dict:
    """
    Compound tool that orchestrates multiple API calls with asyncio:

    Execution Flow:
    1. Fetches stock price and peers in PARALLEL (Phase 1)
    2. Sort peers by market cap (from peers response) and extract top 3 (Phase 2)
    3. Fetch detailed profiles for top 3 competitors in PARALLEL (Phase 3)
    4. Return complete payload to LLM with top 3 competitors by market cap

    Args:
        ticker: Stock ticker symbol (e.g., "AAPL")

    Returns:
        Dict with stock data and competitor analysis
    """
    client = FMPClient()

    stock_price_task = asyncio.create_task(client.get_stock_price_async(ticker))
    peers_task = asyncio.create_task(client.get_stock_peers_async(ticker))

    stock_price, peers = await asyncio.gather(stock_price_task, peers_task)

    if peers and len(peers) > 0:
        peers_sorted = sorted(peers, key=lambda x: x.get("mktCap", 0), reverse=True)
        top_3_peers_data = peers_sorted[:3]

        logger.info(f"Top 3 competitors by market cap: {[p.get('symbol') for p in top_3_peers_data]}")
    else:
        top_3_peers_data = []

    if not top_3_peers_data:
        return {
            "stock": {
                "ticker": ticker,
                "price": stock_price[0]["price"] if stock_price and len(stock_price) > 0 else None,
                "change": stock_price[0]["change"] if stock_price and len(stock_price) > 0 else None,
                "change_percent": stock_price[0]["changePercentage"] if stock_price and len(stock_price) > 0 else None,
                "volume": stock_price[0]["volume"] if stock_price and len(stock_price) > 0 else None,
                "high": stock_price[0]["dayHigh"] if stock_price and len(stock_price) > 0 else None,
                "low": stock_price[0]["dayLow"] if stock_price and len(stock_price) > 0 else None,
            },
            "competitors": []
        }

    top_3_tickers = [peer.get("symbol") for peer in top_3_peers_data if peer.get("symbol")]

    peer_profile_tasks = []
    for ticker in top_3_tickers:
        task = asyncio.create_task(client.get_company_profile_async(ticker))
        peer_profile_tasks.append(task)

    peer_profiles = await asyncio.gather(*peer_profile_tasks, return_exceptions=True)

    competitor_data = []
    for i, ticker in enumerate(top_3_tickers):
        peer_info = top_3_peers_data[i] if i < len(top_3_peers_data) else {}
        profile = peer_profiles[i] if not isinstance(peer_profiles[i], Exception) else None

        competitor_data.append({
            "ticker": ticker,
            "company_name": profile[0].get("companyName") if profile and len(profile) > 0 else None,
            "industry": profile[0].get("industry") if profile and len(profile) > 0 else None,
            "sector": profile[0].get("sector") if profile and len(profile) > 0 else None,
            "market_cap": peer_info.get("mktCap"),
            "description": profile[0].get("description") if profile and len(profile) > 0 else None,
            "price": profile[0].get("price") if profile and len(profile) > 0 else None,
        })

    return {
        "stock": {
            "ticker": ticker,
            "price": stock_price[0]["price"] if stock_price and len(stock_price) > 0 else None,
            "change": stock_price[0]["change"] if stock_price and len(stock_price) > 0 else None,
            "change_percent": stock_price[0]["changePercentage"] if stock_price and len(stock_price) > 0 else None,
            "volume": stock_price[0]["volume"] if stock_price and len(stock_price) > 0 else None,
            "high": stock_price[0]["dayHigh"] if stock_price and len(stock_price) > 0 else None,
            "low": stock_price[0]["dayLow"] if stock_price and len(stock_price) > 0 else None,
        },
        "competitors": competitor_data
    }


async def get_stock_exchange_and_market_status(ticker: str) -> dict:
    """
    Get stock price with exchange and market status information
    Demonstrates orchestration by combining stock data with market status
    """
    try:
        client = FMPClient()

        stock_price_task = asyncio.create_task(client.get_stock_price_async(ticker))
        stock_price = await stock_price_task

        if not stock_price or len(stock_price) == 0:
            return {
                "error": f"No data found for ticker {ticker}",
                "ticker": ticker
            }

        exchange = stock_price[0].get("exchange")
        if not exchange:
            return {
                "error": "Exchange information not available",
                "ticker": ticker,
                "stock_price": stock_price[0]
            }

        market_status = client.get_market_status(exchange)

        result = {
            "ticker": ticker,
            "price": stock_price[0].get("price"),
            "exchange": exchange,
            "exchange_name": stock_price[0].get("exchangeName"),
            "market_status": market_status[0] if market_status and len(market_status) > 0 else None
        }

        return result

    except Exception as e:
        return {
            "error": str(e),
            "ticker": ticker,
            "message": "Failed to fetch stock exchange and market status"
        }