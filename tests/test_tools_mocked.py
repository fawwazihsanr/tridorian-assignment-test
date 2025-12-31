"""
Unit Tests for Stock Analysis Tools

Tests both positive and negative scenarios for all tools
Uses MagicMock and patch to prevent real API calls
"""
import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, MagicMock, patch

from agents.stock_analysis_agent.tools.simple_tools import get_stock_price
from agents.stock_analysis_agent.tools.independent_tools import get_market_status
from agents.stock_analysis_agent.tools.compound_tools import (
    analyze_stock_competitors,
    get_stock_exchange_and_market_status
)


class TestSimpleTools:
    """Test simple stock price tool"""

    @patch("agents.stock_analysis_agent.tools.simple_tools.FMPClient", autospec=False)
    def test_get_stock_price_success(self, mock_client_class):
        """Test successful stock price fetch (Positive)"""
        # Setup mock client instance
        mock_client = MagicMock()
        mock_client.get_stock_price.return_value = [
            {
                "symbol": "AAPL",
                "price": 178.52,
                "change": 1.25,
                "changesPercentage": 0.71,
                "volume": 52000000,
                "dayHigh": 179.80,
                "dayLow": 177.20
            }
        ]
        mock_client_class.return_value = mock_client

        result = get_stock_price("AAPL")

        assert result["ticker"] == "AAPL"
        assert result["price"] == 178.52
        assert result["change"] == 1.25
        assert result["volume"] == 52000000
        assert "error" not in result

    @patch("agents.stock_analysis_agent.tools.simple_tools.FMPClient", autospec=False)
    def test_get_stock_price_lowercase_ticker(self, mock_client_class):
        """Test stock price fetch with lowercase ticker (Positive)"""
        mock_client = MagicMock()
        mock_client.get_stock_price.return_value = [
            {
                "symbol": "AAPL",
                "price": 178.52,
                "change": 1.25,
                "changesPercentage": 0.71,
                "volume": 52000000,
                "dayHigh": 179.80,
                "dayLow": 177.20
            }
        ]
        mock_client_class.return_value = mock_client

        result = get_stock_price("aapl")

        # Should convert to uppercase
        assert result["ticker"] == "AAPL"
        assert result["price"] == 178.52

    @patch("agents.stock_analysis_agent.tools.simple_tools.FMPClient", autospec=False)
    def test_get_stock_price_no_data(self, mock_client_class):
        """Test stock price fetch with no data (Negative)"""
        mock_client = MagicMock()
        mock_client.get_stock_price.return_value = []
        mock_client_class.return_value = mock_client

        result = get_stock_price("INVALID")

        assert "error" in result
        assert result["ticker"] == "INVALID"

    @patch("agents.stock_analysis_agent.tools.simple_tools.FMPClient", autospec=False)
    def test_get_stock_price_api_error(self, mock_client_class):
        """Test stock price fetch with API error (Negative)"""
        mock_client = MagicMock()
        mock_client.get_stock_price.side_effect = Exception("API Error")
        mock_client_class.return_value = mock_client

        result = get_stock_price("AAPL")

        assert "error" in result
        assert "message" in result


class TestIndependentTools:
    """Test independent market status tool"""

    @patch("agents.stock_analysis_agent.tools.independent_tools.FMPClient", autospec=False)
    def test_get_market_status_with_exchange(self, mock_client_class):
        """Test market status for specific exchange (Positive)"""
        mock_client = MagicMock()
        mock_client.get_market_status.return_value = [
            {
                "exchange": "NASDAQ",
                "isMarketOpen": False,
                "openingHour": "09:30 AM -05:00",
                "closingHour": "04:00 PM -05:00",
                "timezone": "America/New_York"
            }
        ]
        mock_client_class.return_value = mock_client

        result = get_market_status("NASDAQ")

        assert result["exchange"] == "NASDAQ"
        assert result["is_market_open"] == False
        assert "market_status" in result

    @patch("agents.stock_analysis_agent.tools.independent_tools.FMPClient", autospec=False)
    def test_get_market_status_without_exchange(self, mock_client_class):
        """Test market status for all exchanges (Positive)"""
        mock_client = MagicMock()
        mock_client.get_all_market_status.return_value = [
            {"exchange": "NASDAQ", "isMarketOpen": True},
            {"exchange": "NYSE", "isMarketOpen": True}
        ]
        mock_client_class.return_value = mock_client

        result = get_market_status(None)

        assert "exchanges" in result
        assert len(result["exchanges"]) == 2

    @patch("agents.stock_analysis_agent.tools.independent_tools.FMPClient", autospec=False)
    def test_get_market_status_no_data(self, mock_client_class):
        """Test market status with no data (Negative)"""
        mock_client = MagicMock()
        mock_client.get_market_status.return_value = []
        mock_client_class.return_value = mock_client

        result = get_market_status("NYSE")

        assert "error" in result

    @patch("agents.stock_analysis_agent.tools.independent_tools.FMPClient", autospec=False)
    def test_get_market_status_api_error(self, mock_client_class):
        """Test market status with API error (Negative)"""
        mock_client = MagicMock()
        mock_client.get_market_status.side_effect = Exception("API Error")
        mock_client_class.return_value = mock_client

        result = get_market_status("NASDAQ")

        assert "error" in result


class TestCompoundTools:
    """Test compound tools with orchestration and parallel processing"""

    @pytest.mark.asyncio
    @patch("agents.stock_analysis_agent.tools.compound_tools.FMPClient", autospec=False)
    async def test_analyze_stock_competitors_success(self, mock_client_class):
        """Test successful competitor analysis (Positive)"""
        mock_client = MagicMock()

        # Mock async methods with complete data
        async def mock_price(ticker):
            return [
                {
                    "price": 178.52,
                    "change": 1.25,
                    "changePercentage": 0.71,
                    "volume": 52000000,
                    "dayHigh": 179.80,
                    "dayLow": 177.20
                }
            ]

        async def mock_peers(ticker):
            return ["MSFT", "GOOGL", "META", "AMZN", "NVDA"]

        async def mock_profile(ticker):
            return [
                {
                    "companyName": "Microsoft" if ticker == "MSFT" else "Google" if ticker == "GOOGL" else "Meta",
                    "industry": "Software",
                    "sector": "Technology",
                    "mktCap": 2800000000000,
                    "description": "Technology company"
                }
            ]

        mock_client.get_stock_price_async = mock_price
        mock_client.get_stock_peers_async = mock_peers
        mock_client.get_company_profile_async = mock_profile
        mock_client_class.return_value = mock_client

        result = await analyze_stock_competitors("AAPL")

        assert "stock" in result
        assert result["stock"]["ticker"] == "AAPL"
        assert result["stock"]["price"] == 178.52
        assert "competitors" in result
        assert len(result["competitors"]) == 3

    @pytest.mark.asyncio
    @patch("agents.stock_analysis_agent.tools.compound_tools.FMPClient", autospec=False)
    async def test_analyze_stock_competitors_no_peers(self, mock_client_class):
        """Test competitor analysis with no peers (Negative)"""
        mock_client = MagicMock()

        async def mock_price(ticker):
            return [
                {
                    "price": 178.52,
                    "change": 1.25,
                    "changePercentage": 0.71,
                    "volume": 52000000,
                    "dayHigh": 179.80,
                    "dayLow": 177.20
                }
            ]

        async def mock_peers(ticker):
            return []

        mock_client.get_stock_price_async = mock_price
        mock_client.get_stock_peers_async = mock_peers
        mock_client_class.return_value = mock_client

        result = await analyze_stock_competitors("AAPL")

        assert "stock" in result
        assert result["competitors"] == []

    @pytest.mark.asyncio
    @patch("agents.stock_analysis_agent.tools.compound_tools.FMPClient", autospec=False)
    async def test_analyze_stock_competitors_api_error(self, mock_client_class):
        """Test competitor analysis with API error (Negative)"""
        mock_client = MagicMock()

        async def mock_error(ticker):
            raise Exception("API Error")

        mock_client.get_stock_price_async = mock_error
        mock_client_class.return_value = mock_client

        with pytest.raises(Exception):
            await analyze_stock_competitors("AAPL")

    @pytest.mark.asyncio
    @patch("agents.stock_analysis_agent.tools.compound_tools.FMPClient", autospec=False)
    async def test_get_stock_exchange_and_market_status_success(self, mock_client_class):
        """Test successful stock exchange and market status (Positive)"""
        mock_client = MagicMock()

        async def mock_price(ticker):
            return [
                {
                    "price": 313.56,
                    "exchange": "NASDAQ",
                    "exchangeName": "NASDAQ Stock Exchange"
                }
            ]

        mock_client.get_stock_price_async = mock_price
        mock_client.get_market_status.return_value = [
            {
                "exchange": "NASDAQ",
                "isMarketOpen": False,
                "openingHour": "09:30 AM -05:00",
                "closingHour": "04:00 PM -05:00"
            }
        ]
        mock_client_class.return_value = mock_client

        result = await get_stock_exchange_and_market_status("GOOGL")

        assert result["ticker"] == "GOOGL"
        assert result["price"] == 313.56
        assert result["exchange"] == "NASDAQ"
        assert "market_status" in result

    @pytest.mark.asyncio
    @patch("agents.stock_analysis_agent.tools.compound_tools.FMPClient", autospec=False)
    async def test_get_stock_exchange_and_market_status_no_data(self, mock_client_class):
        """Test exchange and market status with no data (Negative)"""
        mock_client = MagicMock()

        async def mock_price(ticker):
            return []

        mock_client.get_stock_price_async = mock_price
        mock_client_class.return_value = mock_client

        result = await get_stock_exchange_and_market_status("INVALID")

        assert "error" in result

    @pytest.mark.asyncio
    @patch("agents.stock_analysis_agent.tools.compound_tools.FMPClient", autospec=False)
    async def test_get_stock_exchange_and_market_status_no_exchange_info(self, mock_client_class):
        """Test exchange and market status without exchange info (Negative)"""
        mock_client = MagicMock()

        async def mock_price(ticker):
            return [{"price": 100.0}]  # No exchange field

        mock_client.get_stock_price_async = mock_price
        mock_client_class.return_value = mock_client

        result = await get_stock_exchange_and_market_status("AAPL")

        assert "error" in result
        assert "Exchange information not available" in result["error"]


class TestToolInputValidation:
    """Test input validation for tools"""

    @patch("agents.stock_analysis_agent.tools.simple_tools.FMPClient", autospec=False)
    def test_get_stock_price_empty_ticker(self, mock_client_class):
        """Test stock price tool with empty ticker (Negative)"""
        mock_client = MagicMock()
        mock_client.get_stock_price.return_value = []
        mock_client_class.return_value = mock_client

        result = get_stock_price("")

        assert "error" in result

    @patch("agents.stock_analysis_agent.tools.simple_tools.FMPClient", autospec=False)
    def test_get_stock_price_special_characters(self, mock_client_class):
        """Test stock price tool with special characters (Negative)"""
        mock_client = MagicMock()
        mock_client.get_stock_price.return_value = []
        mock_client_class.return_value = mock_client

        result = get_stock_price("AAPL@#$")

        assert "error" in result

    @pytest.mark.asyncio
    @patch("agents.stock_analysis_agent.tools.compound_tools.FMPClient", autospec=False)
    async def test_analyze_competitors_empty_ticker(self, mock_client_class):
        """Test competitor analysis with empty ticker (Negative)"""
        mock_client = MagicMock()

        async def mock_empty_price(ticker):
            return []

        async def mock_empty_peers(ticker):
            return []

        mock_client.get_stock_price_async = mock_empty_price
        mock_client.get_stock_peers_async = mock_empty_peers
        mock_client_class.return_value = mock_client

        result = await analyze_stock_competitors("")

        assert "stock" in result


class TestParallelExecution:
    """Test parallel execution in compound tools"""

    @pytest.mark.asyncio
    @patch("agents.stock_analysis_agent.tools.compound_tools.FMPClient", autospec=False)
    async def test_parallel_execution_speed(self, mock_client_class):
        """Test that parallel execution is faster than sequential (Positive)"""
        import time

        mock_client = MagicMock()

        async def slow_price_call(ticker):
            await asyncio.sleep(0.05)  # Simulate API delay
            return [
                {
                    "price": 178.52,
                    "change": 1.25,
                    "changePercentage": 0.71,
                    "volume": 52000000,
                    "dayHigh": 179.80,
                    "dayLow": 177.20
                }
            ]

        async def slow_peers_call(ticker):
            await asyncio.sleep(0.05)  # Simulate API delay
            return ["MSFT", "GOOGL", "META", "AMZN", "NVDA"]

        async def slow_profile_call(ticker):
            await asyncio.sleep(0.05)  # Simulate API delay
            return [
                {
                    "companyName": "Microsoft",
                    "industry": "Software",
                    "sector": "Technology",
                    "mktCap": 2800000000000,
                    "description": "Technology company"
                }
            ]

        mock_client.get_stock_price_async = slow_price_call
        mock_client.get_stock_peers_async = slow_peers_call
        mock_client.get_company_profile_async = slow_profile_call
        mock_client_class.return_value = mock_client

        # Measure execution time
        start = time.time()
        result = await analyze_stock_competitors("AAPL")
        elapsed = time.time() - start

        # Parallel execution should be faster than sequential
        # Phase 1: 2 parallel calls (max 0.05s)
        # Phase 2: 3 parallel calls (max 0.05s)
        # Total: ~0.1-0.15s (vs 0.25s sequential)
        assert elapsed < 0.25  # Should complete in under 0.25s
        assert "stock" in result
