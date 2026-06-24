"""Agno integration for IntelliContext SDK.

This module provides seamless integration with Agno (formerly Phidata),
enabling automatic context optimization for Agno agents.

Components:
1. IntelliContextAgnoModel - Wraps any Agno model to apply IntelliContext transforms
2. create_intellicontext_hooks - Creates pre/post hooks for Agno agents
3. optimize_messages - Standalone function for manual optimization

Example:
    from agno.agent import Agent
    from agno.models.openai import OpenAIChat
    from intellicontext.integrations.agno import IntelliContextAgnoModel

    # Wrap any Agno model
    model = OpenAIChat(id="gpt-4o")
    optimized_model = IntelliContextAgnoModel(model)

    # Use with agent
    agent = Agent(model=optimized_model)
    response = agent.run("Hello!")
"""

from .hooks import (
    IntelliContextPostHook,
    IntelliContextPreHook,
    HookMetrics,
    create_intellicontext_hooks,
)
from .model import (
    IntelliContextAgnoModel,
    OptimizationMetrics,
    agno_available,
    optimize_messages,
)
from .providers import get_intellicontext_provider, get_model_name_from_agno

__all__ = [
    # Model wrapper
    "IntelliContextAgnoModel",
    "OptimizationMetrics",
    "agno_available",
    "optimize_messages",
    # Hooks
    "create_intellicontext_hooks",
    "IntelliContextPreHook",
    "IntelliContextPostHook",
    "HookMetrics",
    # Provider detection
    "get_intellicontext_provider",
    "get_model_name_from_agno",
]
