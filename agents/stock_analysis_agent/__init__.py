"""
Stock Analysis Agent
A conversational AI agent demonstrating orchestration and parallel processing
"""

from .agent import agent as _agent

# Export both 'agent' and 'root_agent' (ADK requires root_agent)
agent = _agent
root_agent = _agent

__all__ = ["agent", "root_agent"]
