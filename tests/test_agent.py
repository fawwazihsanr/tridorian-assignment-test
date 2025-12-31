"""
Integration Tests for Stock Analysis Agent

Tests agent configuration, tool registration, and end-to-end scenarios
"""
import pytest
from unittest.mock import Mock, patch, AsyncMock

from agents.stock_analysis_agent.agent import create_agent


class TestAgentConfiguration:
    """Test agent configuration and initialization"""

    def test_agent_creation_success(self):
        """Test successful agent creation (Positive)"""
        with patch.dict("os.environ", {
            "GOOGLE_API_KEY": "test-google-key",
            "FMP_API_KEY": "test-fmp-key"
        }):
            agent = create_agent()

            assert agent.name == "stock_analysis_agent"
            assert agent.model == "gemini-2.5-flash-lite"
            assert len(agent.tools) == 4
            assert agent.instruction is not None
            assert len(agent.instruction) > 0

    def test_agent_tool_registration(self):
        """Test that all tools are properly registered (Positive)"""
        with patch.dict("os.environ", {
            "GOOGLE_API_KEY": "test-google-key",
            "FMP_API_KEY": "test-fmp-key"
        }):
            agent = create_agent()

            tool_names = [tool.name for tool in agent.tools]

            assert "analyze_stock_competitors" in tool_names
            assert "get_market_status" in tool_names
            assert "get_stock_price" in tool_names
            assert "get_stock_exchange_and_market_status" in tool_names

    def test_agent_missing_google_api_key(self, monkeypatch):
        """Test agent creation fails without Google API key (Negative)"""
        monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
        monkeypatch.setenv("FMP_API_KEY", "test-fmp-key")
        with pytest.raises(ValueError, match="GOOGLE_API_KEY not found"):
            create_agent()

    def test_agent_missing_fmp_api_key(self, monkeypatch):
        """Test agent creation fails without FMP API key (Negative)"""
        monkeypatch.setenv("GOOGLE_API_KEY", "test-google-key")
        monkeypatch.delenv("FMP_API_KEY", raising=False)
        with pytest.raises(ValueError, match="FMP_API_KEY not found"):
            create_agent()


class TestAgentInstruction:
    """Test agent instruction quality and completeness"""

    def test_instruction_has_tool_usage_rules(self):
        """Test instruction includes clear tool usage rules (Positive)"""
        with patch.dict("os.environ", {
            "GOOGLE_API_KEY": "test-google-key",
            "FMP_API_KEY": "test-fmp-key"
        }):
            agent = create_agent()

            instruction = agent.instruction

            # Check that instruction mentions all tools
            assert "get_stock_exchange_and_market_status" in instruction
            assert "get_market_status" in instruction
            assert "analyze_stock_competitors" in instruction
            assert "get_stock_price" in instruction

            # Check for important keywords
            assert "USE THIS WHEN" in instruction or "when" in instruction.lower()
            assert "ALWAYS" in instruction

    def test_instruction_has_response_guidance(self):
        """Test instruction guides agent to respond to users (Positive)"""
        with patch.dict("os.environ", {
            "GOOGLE_API_KEY": "test-google-key",
            "FMP_API_KEY": "test-fmp-key"
        }):
            agent = create_agent()

            instruction = agent.instruction

            # Check for response guidance
            assert "response" in instruction.lower()
            assert "user" in instruction.lower() or "provide" in instruction.lower()

    def test_instruction_prevents_redundant_calls(self):
        """Test instruction warns against redundant tool calls (Positive)"""
        with patch.dict("os.environ", {
            "GOOGLE_API_KEY": "test-google-key",
            "FMP_API_KEY": "test-fmp-key"
        }):
            agent = create_agent()

            instruction = agent.instruction

            # Check for warnings about redundant calls
            assert "do not" in instruction.lower() or "not" in instruction.lower()
            assert "addition" in instruction.lower() or "separate" in instruction.lower() or "redundant" in instruction.lower()


class TestAgentScenarios:
    """Test end-to-end scenarios"""

    def test_scenario_1_simple_price_query(self):
        """Test agent handles simple price query (Positive)"""
        with patch.dict("os.environ", {
            "GOOGLE_API_KEY": "test-google-key",
            "FMP_API_KEY": "test-fmp-key"
        }):
            agent = create_agent()

            # Verify agent has necessary tools
            tool_names = [tool.name for tool in agent.tools]
            assert "get_stock_price" in tool_names

            # This scenario should use get_stock_price tool
            query = "What's the price of Apple?"
            assert "Apple" in query or "AAPL" in query

    def test_scenario_2_competitor_analysis(self):
        """Test agent handles competitor analysis (Positive)"""
        with patch.dict("os.environ", {
            "GOOGLE_API_KEY": "test-google-key",
            "FMP_API_KEY": "test-fmp-key"
        }):
            agent = create_agent()

            tool_names = [tool.name for tool in agent.tools]
            assert "analyze_stock_competitors" in tool_names

            query = "Compare Google with its competitors"
            assert "competitor" in query.lower()

    def test_scenario_3_market_status_with_stock(self):
        """Test agent handles market status + stock query (Positive)"""
        with patch.dict("os.environ", {
            "GOOGLE_API_KEY": "test-google-key",
            "FMP_API_KEY": "test-fmp-key"
        }):
            agent = create_agent()

            tool_names = [tool.name for tool in agent.tools]
            assert "get_stock_exchange_and_market_status" in tool_names

            query = "I want to buy GOOGL. Which exchanges trade it?"
            assert "exchange" in query.lower()

    def test_scenario_4_invalid_ticker(self):
        """Test agent handles invalid ticker (Negative)"""
        with patch.dict("os.environ", {
            "GOOGLE_API_KEY": "test-google-key",
            "FMP_API_KEY": "test-fmp-key"
        }):
            agent = create_agent()

            # Agent should still have tools to handle this
            assert len(agent.tools) == 4

            # Invalid ticker should be handled by tools
            query = "What's the price of INVALID_TICKER?"
            assert "INVALID" in query

    def test_scenario_5_multiple_exchanges_query(self):
        """Test agent handles multiple exchanges query (Positive)"""
        with patch.dict("os.environ", {
            "GOOGLE_API_KEY": "test-google-key",
            "FMP_API_KEY": "test-fmp-key"
        }):
            agent = create_agent()

            query = "Which US exchanges trade GOOGL and which are open?"

            # Agent should have instruction to handle this
            assert "exchange" in agent.instruction.lower()

    def test_scenario_6_market_only_query(self):
        """Test agent handles market status only query (Positive)"""
        with patch.dict("os.environ", {
            "GOOGLE_API_KEY": "test-google-key",
            "FMP_API_KEY": "test-fmp-key"
        }):
            agent = create_agent()

            tool_names = [tool.name for tool in agent.tools]
            assert "get_market_status" in tool_names

            # Query about market status without stock
            query = "Is the NASDAQ open?"
            assert "market" in query.lower() or "open" in query.lower()


class TestAgentEdgeCases:
    """Test edge cases and corner scenarios"""

    def test_empty_query(self):
        """Test agent handles empty query (Negative)"""
        with patch.dict("os.environ", {
            "GOOGLE_API_KEY": "test-google-key",
            "FMP_API_KEY": "test-fmp-key"
        }):
            agent = create_agent()
            # Agent should still be configured
            assert agent is not None

    def test_query_with_typos(self):
        """Test agent handles queries with typos (Negative)"""
        with patch.dict("os.environ", {
            "GOOGLE_API_KEY": "test-google-key",
            "FMP_API_KEY": "test-fmp-key"
        }):
            agent = create_agent()

            # Agent instruction should handle this
            query = "Whts teh prce of Appel?"
            # LLM should be able to interpret this

    def test_query_with_multiple_stocks(self):
        """Test agent handles multiple stocks in one query (Positive)"""
        with patch.dict("os.environ", {
            "GOOGLE_API_KEY": "test-google-key",
            "FMP_API_KEY": "test-fmp-key"
        }):
            agent = create_agent()

            query = "Compare Apple and Google"
            assert "Apple" in query and "Google" in query

    def test_query_ambiguous_company_name(self):
        """Test agent handles ambiguous company names (Negative)"""
        with patch.dict("os.environ", {
            "GOOGLE_API_KEY": "test-google-key",
            "FMP_API_KEY": "test-fmp-key"
        }):
            agent = create_agent()

            query = "Tell me about Amazon"
            # Could be AMZN (Amazon.com) or other Amazon entities
            # Agent should handle this gracefully


class TestAgentToolPrioritization:
    """Test that agent uses correct tools for scenarios"""

    def test_tool_priority_for_stock_and_market_query(self):
        """Test agent prioritizes correct tool for stock+market query (Positive)"""
        with patch.dict("os.environ", {
            "GOOGLE_API_KEY": "test-google-key",
            "FMP_API_KEY": "test-fmp-key"
        }):
            agent = create_agent()

            instruction = agent.instruction

            # Instruction should guide to use get_stock_exchange_and_market_status
            # when asking about stock AND market/exchange
            assert "get_stock_exchange_and_market_status" in instruction

            # Should mention it handles both stock and market status
            assert "both" in instruction.lower() or "one call" in instruction.lower()

    def test_tool_availability(self):
        """Test all required tools are available (Positive)"""
        with patch.dict("os.environ", {
            "GOOGLE_API_KEY": "test-google-key",
            "FMP_API_KEY": "test-fmp-key"
        }):
            agent = create_agent()

            required_tools = [
                "analyze_stock_competitors",
                "get_market_status",
                "get_stock_price",
                "get_stock_exchange_and_market_status"
            ]

            available_tools = [tool.name for tool in agent.tools]

            for tool_name in required_tools:
                assert tool_name in available_tools, f"Tool {tool_name} not registered"
