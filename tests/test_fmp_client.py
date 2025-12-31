"""
Unit Tests for FMP Client

Tests both positive and negative scenarios for the FMP API client
"""
import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
import aiohttp
import requests

from agents.stock_analysis_agent.fmp_client import FMPClient


class TestFMPClientInitialization:
    """Test FMP Client initialization"""

    def test_init_with_api_key(self, monkeypatch):
        """Test successful initialization with API key"""
        # Use a unique key for this test
        monkeypatch.setenv("FMP_API_KEY", "test-client-api-key")
        client = FMPClient()
        assert client.API_KEY == "test-client-api-key"
        assert client.BASE_URL == "https://financialmodelingprep.com/stable/"

    def test_init_without_api_key(self, monkeypatch):
        """Test initialization fails without API key (Negative)"""
        monkeypatch.delenv("FMP_API_KEY", raising=False)
        with pytest.raises(ValueError, match="FMP_API_KEY not found"):
            FMPClient()


class TestFMPClientAsyncMethods:
    """Test async methods of FMP Client"""

    @pytest.mark.asyncio
    async def test_get_stock_price_async_success(self, monkeypatch):
        """Test successful stock price fetch (Positive)"""
        monkeypatch.setenv("FMP_API_KEY", "test-api-key")

        # Create mock response
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.json = AsyncMock(return_value=[
            {"symbol": "AAPL", "price": 178.52}
        ])

        # Create mock for the GET request context manager
        mock_get_context_manager = AsyncMock()
        mock_get_context_manager.__aenter__ = AsyncMock(return_value=mock_response)
        mock_get_context_manager.__aexit__ = AsyncMock(return_value=None)

        # Create mock session - get() should return context manager directly (not a coroutine)
        mock_session = AsyncMock()
        mock_session.get = Mock(return_value=mock_get_context_manager)
        mock_session.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session.__aexit__ = AsyncMock(return_value=None)

        with patch("aiohttp.ClientSession", return_value=mock_session):
            client = FMPClient()
            result = await client.get_stock_price_async("AAPL")

            assert len(result) == 1
            assert result[0]["symbol"] == "AAPL"
            assert result[0]["price"] == 178.52

    @pytest.mark.asyncio
    async def test_get_stock_price_async_invalid_ticker(self, monkeypatch):
        """Test stock price fetch with invalid ticker (Negative)"""
        monkeypatch.setenv("FMP_API_KEY", "test-api-key")

        mock_response = AsyncMock()
        mock_response.status = 404
        mock_response.json = AsyncMock(return_value={"error": "Invalid ticker"})

        mock_get_context_manager = AsyncMock()
        mock_get_context_manager.__aenter__ = AsyncMock(return_value=mock_response)
        mock_get_context_manager.__aexit__ = AsyncMock(return_value=None)

        mock_session = AsyncMock()
        mock_session.get = Mock(return_value=mock_get_context_manager)
        mock_session.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session.__aexit__ = AsyncMock(return_value=None)

        with patch("aiohttp.ClientSession", return_value=mock_session):
            client = FMPClient()
            result = await client.get_stock_price_async("INVALID")

            # Should still return the error response
            assert "error" in str(result) or isinstance(result, list)

    @pytest.mark.asyncio
    async def test_get_company_profile_async_success(self, monkeypatch):
        """Test successful company profile fetch (Positive)"""
        monkeypatch.setenv("FMP_API_KEY", "test-api-key")

        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.json = AsyncMock(return_value=[
            {"symbol": "AAPL", "companyName": "Apple Inc.", "industry": "Technology"}
        ])

        mock_get_context_manager = AsyncMock()
        mock_get_context_manager.__aenter__ = AsyncMock(return_value=mock_response)
        mock_get_context_manager.__aexit__ = AsyncMock(return_value=None)

        mock_session = AsyncMock()
        mock_session.get = Mock(return_value=mock_get_context_manager)
        mock_session.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session.__aexit__ = AsyncMock(return_value=None)

        with patch("aiohttp.ClientSession", return_value=mock_session):
            client = FMPClient()
            result = await client.get_company_profile_async("AAPL")

            assert len(result) == 1
            assert result[0]["companyName"] == "Apple Inc."

    @pytest.mark.asyncio
    async def test_get_stock_peers_async_success(self, monkeypatch):
        """Test successful stock peers fetch (Positive)"""
        monkeypatch.setenv("FMP_API_KEY", "test-api-key")

        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.json = AsyncMock(return_value=["MSFT", "GOOGL", "META"])

        mock_get_context_manager = AsyncMock()
        mock_get_context_manager.__aenter__ = AsyncMock(return_value=mock_response)
        mock_get_context_manager.__aexit__ = AsyncMock(return_value=None)

        mock_session = AsyncMock()
        mock_session.get = Mock(return_value=mock_get_context_manager)
        mock_session.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session.__aexit__ = AsyncMock(return_value=None)

        with patch("aiohttp.ClientSession", return_value=mock_session):
            client = FMPClient()
            result = await client.get_stock_peers_async("AAPL")

            assert len(result) == 3
            assert "MSFT" in result
            assert "GOOGL" in result
            assert "META" in result

    @pytest.mark.asyncio
    async def test_get_stock_peers_async_empty_response(self, monkeypatch):
        """Test stock peers fetch with empty response (Negative)"""
        monkeypatch.setenv("FMP_API_KEY", "test-api-key")

        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.json = AsyncMock(return_value=[])

        mock_get_context_manager = AsyncMock()
        mock_get_context_manager.__aenter__ = AsyncMock(return_value=mock_response)
        mock_get_context_manager.__aexit__ = AsyncMock(return_value=None)

        mock_session = AsyncMock()
        mock_session.get = Mock(return_value=mock_get_context_manager)
        mock_session.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session.__aexit__ = AsyncMock(return_value=None)

        with patch("aiohttp.ClientSession", return_value=mock_session):
            client = FMPClient()
            result = await client.get_stock_peers_async("AAPL")

            assert result == []


class TestFMPClientSyncMethods:
    """Test sync methods of FMP Client"""

    def test_get_market_status_success(self, monkeypatch):
        """Test successful market status fetch (Positive)"""
        monkeypatch.setenv("FMP_API_KEY", "test-api-key")

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"exchange": "NASDAQ", "isMarketOpen": True}
        ]

        with patch("requests.get", return_value=mock_response):
            client = FMPClient()
            result = client.get_market_status("NASDAQ")

            assert len(result) == 1
            assert result[0]["isMarketOpen"] == True

    def test_get_market_status_invalid_exchange(self, monkeypatch):
        """Test market status fetch with invalid exchange (Negative)"""
        monkeypatch.setenv("FMP_API_KEY", "test-api-key")

        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.json.return_value = {"error": "Exchange not found"}

        with patch("requests.get", return_value=mock_response):
            client = FMPClient()
            result = client.get_market_status("INVALID")

            # Should still return error response
            assert isinstance(result, dict) or isinstance(result, list)

    def test_get_stock_price_sync_success(self, monkeypatch):
        """Test successful sync stock price fetch (Positive)"""
        monkeypatch.setenv("FMP_API_KEY", "test-api-key")

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"symbol": "AAPL", "price": 178.52}
        ]

        with patch("requests.get", return_value=mock_response):
            client = FMPClient()
            result = client.get_stock_price("AAPL")

            assert len(result) == 1
            assert result[0]["price"] == 178.52


class TestFMPClientErrorHandling:
    """Test error handling in FMP Client"""

    @pytest.mark.asyncio
    async def test_api_key_error_async(self, monkeypatch):
        """Test API key error in async methods (Negative)"""
        monkeypatch.setenv("FMP_API_KEY", "invalid-key")

        mock_response = AsyncMock()
        mock_response.status = 403
        mock_response.json = AsyncMock(return_value={
            "Error Message": "Invalid API key"
        })

        mock_get_context_manager = AsyncMock()
        mock_get_context_manager.__aenter__ = AsyncMock(return_value=mock_response)
        mock_get_context_manager.__aexit__ = AsyncMock(return_value=None)

        mock_session = AsyncMock()
        mock_session.get = Mock(return_value=mock_get_context_manager)
        mock_session.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session.__aexit__ = AsyncMock(return_value=None)

        with patch("aiohttp.ClientSession", return_value=mock_session):
            client = FMPClient()
            result = await client.get_stock_price_async("AAPL")

            # Should return the error response from the API
            assert isinstance(result, dict) or isinstance(result, list)
            if isinstance(result, dict):
                assert "Error Message" in result

    def test_api_key_error_sync(self, monkeypatch):
        """Test API key error in sync methods (Negative)"""
        monkeypatch.setenv("FMP_API_KEY", "invalid-key")

        mock_response = Mock()
        mock_response.status_code = 403
        mock_response.json.return_value = {
            "Error Message": "Invalid API key"
        }

        with patch("requests.get", return_value=mock_response):
            client = FMPClient()
            result = client.get_stock_price("AAPL")

            # Should handle the error gracefully
            assert isinstance(result, list) or isinstance(result, dict)

    @pytest.mark.asyncio
    async def test_network_error_async(self, monkeypatch):
        """Test network error in async methods (Negative)"""
        monkeypatch.setenv("FMP_API_KEY", "test-api-key")

        mock_session = AsyncMock()
        mock_session.get.side_effect = Exception("Network error")

        with patch("aiohttp.ClientSession", return_value=mock_session):
            client = FMPClient()
            with pytest.raises(Exception):
                await client.get_stock_price_async("AAPL")

    def test_network_error_sync(self, monkeypatch):
        """Test network error in sync methods (Negative)"""
        monkeypatch.setenv("FMP_API_KEY", "test-api-key")

        with patch("requests.get", side_effect=Exception("Network error")):
            client = FMPClient()
            with pytest.raises(Exception):
                client.get_stock_price("AAPL")
