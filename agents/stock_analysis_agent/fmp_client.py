import asyncio
import pdb

import aiohttp
import requests
import os
import logging
from typing import Dict, List, Optional
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FMPClient:
    BASE_URL = "https://financialmodelingprep.com/stable/"

    def __init__(self):
        self.API_KEY = os.getenv("FMP_API_KEY")

        if not self.API_KEY:
            raise ValueError(
                "FMP_API_KEY not found. Please set it in your .env file or environment variables."
            )

        logger.info(f"FMP Client initialized with API key: {self.API_KEY[:8]}...")

    async def get_stock_price_async(self, ticker: str) -> List[Dict]:
        url = f"{self.BASE_URL}quote?symbol={ticker}"
        params = {"apikey": self.API_KEY}

        logger.info(f"Fetching stock price for {ticker}...")
        logger.info(f"URL: {url}")

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    logger.info(f"Response status: {response.status}")

                    if response.status != 200:
                        error_text = await response.text()
                        logger.error(f"API Error {response.status}: {error_text}")
                        return []

                    try:
                        data = await response.json()
                        logger.info(f"Stock price data received: {data}")
                        return data
                    except Exception as json_error:
                        logger.error(f"JSON parsing error: {json_error}")
                        logger.error(f"Response text: {await response.text()}")
                        return []
        except Exception as e:
            logger.error(f"Error in get_stock_price_async: {e}", exc_info=True)
            return []

    async def get_company_profile_async(self, ticker: str) -> List[Dict]:
        url = f"{self.BASE_URL}profile?symbol={ticker}"
        params = {"apikey": self.API_KEY}

        logger.info(f"Fetching company profile for {ticker}...")

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    logger.info(f"Profile response status: {response.status}")

                    if response.status != 200:
                        error_text = await response.text()
                        logger.error(f"API Error {response.status}: {error_text}")
                        return []

                    try:
                        data = await response.json()
                        logger.info(f"Profile data received: {data}")
                        return data
                    except Exception as json_error:
                        logger.error(f"JSON parsing error: {json_error}")
                        return []
        except Exception as e:
            logger.error(f"Error in get_company_profile_async: {e}", exc_info=True)
            return []

    async def get_stock_peers_async(self, ticker: str) -> List[str]:
        url = f"{self.BASE_URL}stock-peers?symbol={ticker}"
        params = {"tickers": ticker, "apikey": self.API_KEY}

        logger.info(f"Fetching peers for {ticker}...")

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    logger.info(f"Peers response status: {response.status}")

                    if response.status != 200:
                        error_text = await response.text()
                        logger.error(f"API Error {response.status}: {error_text}")
                        return []

                    try:
                        data = await response.json()
                        logger.info(f"Peers data received: {data}")

                        if isinstance(data, list) and len(data) > 0:
                            logger.info(f"Found {len(data)} peers: {data}")
                            return data

                        logger.warning(f"Unexpected peers response format: {data}")
                        return []
                    except Exception as json_error:
                        logger.error(f"JSON parsing error: {json_error}")
                        return []
        except Exception as e:
            logger.error(f"Error in get_stock_peers_async: {e}", exc_info=True)
            return []

    def get_market_status(self, exchange: str) -> Dict:
        url = f"{self.BASE_URL}exchange-market-hours?exchange={exchange}"
        params = {"apikey": self.API_KEY}
        response = requests.get(url, params=params)
        data = response.json()
        logger.info(f"Market status response status: {response.status_code}")
        return data

    def get_all_market_status(self) -> List[Dict]:
        url = f"{self.BASE_URL}all-exchange-market-hours"
        params = {"apikey": self.API_KEY}
        logger.info("Fetching market status...")
        response = requests.get(url, params=params)
        data = response.json()
        logger.info(f"Market status response: {response.status_code}, data: {data}")
        return data

    def get_stock_price(self, ticker: str) -> List[Dict]:
        url = f"{self.BASE_URL}quote?symbol={ticker}"
        params = {"apikey": self.API_KEY}

        logger.info(f"Fetching stock price for {ticker} (sync)...")
        response = requests.get(url, params=params)
        data = response.json()
        logger.info(f"Stock price response: {response.status_code}")
        if response.status_code != 200:
            logger.error(f"API Error: {data}")
        return data
