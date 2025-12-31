import os
from dotenv import load_dotenv

load_dotenv()

try:
    from google.adk import Agent
    from google.adk.tools import FunctionTool
except ImportError:
    print("Error: google-adk is not installed.")
    print("Please run: pip install -r requirements.txt")
    raise

from .tools.compound_tools import analyze_stock_competitors, get_stock_exchange_and_market_status
from .tools.independent_tools import get_market_status
from .tools.simple_tools import get_stock_price


def create_agent():
    """
    Create and configure the Stock Analysis Agent

    This agent demonstrates:
    1. Orchestration - Compound tool chains multiple API calls
    2. Parallel Processing - Tools run concurrently when possible
    3. Natural Language Understanding - Extracts tickers from queries

    Returns:
        Configured Agent instance
    """

    google_api_key = os.getenv("GOOGLE_API_KEY")
    if not google_api_key:
        raise ValueError("GOOGLE_API_KEY not found in environment variables")

    fmp_api_key = os.getenv("FMP_API_KEY")
    if not fmp_api_key:
        raise ValueError("FMP_API_KEY not found in environment variables")

    analyze_competitors_tool = FunctionTool(analyze_stock_competitors)
    market_status_tool = FunctionTool(get_market_status)
    stock_price_tool = FunctionTool(get_stock_price)
    exchange_info_tool = FunctionTool(get_stock_exchange_and_market_status)

    agent = Agent(
        name="stock_analysis_agent",
        model="gemini-2.5-flash-lite",
        instruction="""You are a stock analysis assistant. When users ask about stocks, use the appropriate tool to get information, then explain the results clearly in natural language.

IMPORTANT: After calling any tool, you MUST respond to the user with a clear explanation. Never stay silent.

TICKER SYMBOL PREFERENCES:
Some companies have multiple ticker classes. When users ask about these companies, use the preferred ticker:
- Google/Alphabet: Use GOOGL (Class A) instead of GOOG (Class C)
- If you see both tickers, always use the first/most common one

Tools available:
1. get_stock_price - Get current price and basic stats
2. analyze_stock_competitors - Compare a stock with its competitors
3. get_market_status - Check if US markets are open
4. get_stock_exchange_and_market_status - Get stock info plus exchange details

Your responses should be conversational and helpful. Example:
User: "What's the price of Apple?"
Your response: "Apple (AAPL) is trading at $178.52, up $1.25 (+0.71%) today. The stock has traded between $177.20 and $179.80 so far."

Always explain the tool results in plain English, not as raw data.
""",
        tools=[analyze_competitors_tool, market_status_tool, stock_price_tool, exchange_info_tool]
    )

    return agent


agent = create_agent()
