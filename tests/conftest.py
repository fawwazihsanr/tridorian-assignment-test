"""
Pytest Configuration and Fixtures for Stock Analysis Agent Tests
"""
import os
import sys
import pytest
from unittest.mock import Mock, AsyncMock, patch
import asyncio

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set test environment variables before importing any modules
os.environ.setdefault("GOOGLE_API_KEY", "test-google-api-key")
os.environ.setdefault("FMP_API_KEY", "test-fmp-api-key")


@pytest.fixture
def mock_stock_price_response():
    """Mock successful stock price API response"""
    return [
        {
            "symbol": "AAPL",
            "price": 178.52,
            "change": 1.25,
            "changePercentage": 0.71,
            "volume": 52000000,
            "dayHigh": 179.80,
            "dayLow": 177.20,
            "exchange": "NASDAQ",
            "exchangeName": "NASDAQ Stock Exchange"
        }
    ]


@pytest.fixture
def mock_company_profile_response():
    """Mock successful company profile API response"""
    return [
        {
            "symbol": "AAPL",
            "companyName": "Apple Inc.",
            "industry": "Consumer Electronics",
            "sector": "Technology",
            "mktCap": 2800000000000,
            "description": "Apple Inc. designs, manufactures..."
        }
    ]


@pytest.fixture
def mock_stock_peers_response():
    """Mock successful stock peers API response"""
    return ["MSFT", "GOOGL", "META", "AMZN", "NVDA"]


@pytest.fixture
def mock_market_status_response():
    """Mock successful market status API response"""
    return [
        {
            "exchange": "NASDAQ",
            "name": "NASDAQ",
            "isMarketOpen": False,
            "openingHour": "09:30 AM -05:00",
            "closingHour": "04:00 PM -05:00",
            "timezone": "America/New_York"
        }
    ]


@pytest.fixture
def mock_all_market_status_response():
    """Mock successful all market status API response"""
    return [
        {
            "exchange": "NASDAQ",
            "name": "NASDAQ",
            "isMarketOpen": True,
            "openingHour": "09:30 AM -05:00",
            "closingHour": "04:00 PM -05:00",
            "timezone": "America/New_York"
        },
        {
            "exchange": "NYSE",
            "name": "New York Stock Exchange",
            "isMarketOpen": True,
            "openingHour": "09:30 AM -05:00",
            "closingHour": "04:00 PM -05:00",
            "timezone": "America/New_York"
        }
    ]


@pytest.fixture
def mock_api_error_response():
    """Mock API error response"""
    return {
        "Error Message": "Invalid API key or limit reached"
    }


@pytest.fixture
def mock_empty_response():
    """Mock empty API response"""
    return []


@pytest.fixture
def mock_fmp_client():
    """Mock FMP Client with all methods"""
    client = Mock()

    # Configure async methods
    client.get_stock_price_async = AsyncMock(return_value=[
        {"price": 178.52, "change": 1.25, "changePercentage": 0.71,
         "volume": 52000000, "dayHigh": 179.80, "dayLow": 177.20,
         "exchange": "NASDAQ", "exchangeName": "NASDAQ Stock Exchange"}
    ])

    client.get_company_profile_async = AsyncMock(return_value=[
        {"companyName": "Apple Inc.", "industry": "Consumer Electronics",
         "sector": "Technology", "mktCap": 2800000000000}
    ])

    client.get_stock_peers_async = AsyncMock(return_value=["MSFT", "GOOGL", "META", "AMZN", "NVDA"])

    # Configure sync methods
    client.get_market_status = Mock(return_value=[
        {"exchange": "NASDAQ", "isMarketOpen": False, "openingHour": "09:30 AM -05:00",
         "closingHour": "04:00 PM -05:00", "timezone": "America/New_York"}
    ])

    client.get_all_market_status = Mock(return_value=[
        {"exchange": "NASDAQ", "isMarketOpen": True},
        {"exchange": "NYSE", "isMarketOpen": True}
    ])

    client.get_stock_price = Mock(return_value=[
        {"price": 178.52, "change": 1.25, "changePercentage": 0.71,
         "volume": 52000000, "dayHigh": 179.80, "dayLow": 177.20}
    ])

    return client


@pytest.fixture
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()
