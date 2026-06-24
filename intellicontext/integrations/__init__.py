"""IntelliContext integrations with popular LLM frameworks.

Available integrations:

LangChain (pip install intellicontext[langchain]):
    - IntelliContextChatModel: Drop-in wrapper for any LangChain chat model
    - IntelliContextChatMessageHistory: Automatic conversation compression
    - IntelliContextDocumentCompressor: Relevance-based document filtering
    - IntelliContextToolWrapper: Tool output compression for agents
    - StreamingMetricsTracker: Token counting during streaming
    - IntelliContextLangSmithCallbackHandler: LangSmith trace enrichment

Agno (pip install agno):
    - IntelliContextAgnoModel: Drop-in wrapper for any Agno model
    - IntelliContextPreHook/IntelliContextPostHook: Agent-level hooks for tracking
    - create_intellicontext_hooks: Convenience function to create hook pairs

MCP (Model Context Protocol):
    - IntelliContextMCPCompressor: Compress MCP tool results
    - compress_tool_result: Simple function for tool compression

Example:
    # LangChain integration
    from intellicontext.integrations import IntelliContextChatModel
    # or explicitly:
    from intellicontext.integrations.langchain import IntelliContextChatModel

    # Agno integration
    from intellicontext.integrations.agno import IntelliContextAgnoModel
    # or explicitly:
    from intellicontext.integrations.agno import IntelliContextAgnoModel

    # MCP integration
    from intellicontext.integrations import compress_tool_result
    # or explicitly:
    from intellicontext.integrations.mcp import compress_tool_result
"""

# Re-export from langchain subpackage for backwards compatibility
from .langchain import (
    # Retrievers
    CompressionMetrics,
    # Core
    IntelliContextCallbackHandler,
    # Memory
    IntelliContextChatMessageHistory,
    IntelliContextChatModel,
    IntelliContextDocumentCompressor,
    # LangSmith
    IntelliContextLangSmithCallbackHandler,
    IntelliContextRunnable,
    # Agents
    IntelliContextToolWrapper,
    OptimizationMetrics,
    # Streaming
    StreamingMetrics,
    StreamingMetricsCallback,
    StreamingMetricsTracker,
    ToolCompressionMetrics,
    ToolMetricsCollector,
    # Provider Detection
    detect_provider,
    get_intellicontext_provider,
    get_model_name_from_langchain,
    get_tool_metrics,
    is_langsmith_available,
    is_langsmith_tracing_enabled,
    langchain_available,
    optimize_messages,
    reset_tool_metrics,
    track_async_streaming_response,
    track_streaming_response,
    wrap_tools_with_intellicontext,
)

# Re-export from mcp subpackage for backwards compatibility
from .mcp import (
    DEFAULT_MCP_PROFILES,
    IntelliContextMCPClientWrapper,
    IntelliContextMCPCompressor,
    MCPCompressionResult,
    MCPToolProfile,
    compress_tool_result,
    compress_tool_result_with_metrics,
    create_intellicontext_mcp_proxy,
)

# Re-export from agno subpackage (optional dependency)
try:
    from .agno import (
        IntelliContextAgnoModel,
        IntelliContextPostHook,
        IntelliContextPreHook,
        agno_available,
        create_intellicontext_hooks,
        get_model_name_from_agno,
    )
    from .agno import OptimizationMetrics as AgnoOptimizationMetrics
    from .agno import get_intellicontext_provider as get_agno_provider
    from .agno import optimize_messages as optimize_agno_messages

    _AGNO_AVAILABLE = True
except ImportError:
    _AGNO_AVAILABLE = False

__all__ = [
    # LangChain Core
    "IntelliContextChatModel",
    "IntelliContextCallbackHandler",
    "IntelliContextRunnable",
    "OptimizationMetrics",
    "optimize_messages",
    "langchain_available",
    # Provider Detection
    "detect_provider",
    "get_intellicontext_provider",
    "get_model_name_from_langchain",
    # Memory
    "IntelliContextChatMessageHistory",
    # Retrievers
    "IntelliContextDocumentCompressor",
    "CompressionMetrics",
    # Agents
    "IntelliContextToolWrapper",
    "ToolCompressionMetrics",
    "ToolMetricsCollector",
    "wrap_tools_with_intellicontext",
    "get_tool_metrics",
    "reset_tool_metrics",
    # LangSmith
    "IntelliContextLangSmithCallbackHandler",
    "is_langsmith_available",
    "is_langsmith_tracing_enabled",
    # Streaming
    "StreamingMetricsTracker",
    "StreamingMetricsCallback",
    "StreamingMetrics",
    "track_streaming_response",
    "track_async_streaming_response",
    # MCP
    "IntelliContextMCPCompressor",
    "IntelliContextMCPClientWrapper",
    "MCPCompressionResult",
    "MCPToolProfile",
    "compress_tool_result",
    "compress_tool_result_with_metrics",
    "create_intellicontext_mcp_proxy",
    "DEFAULT_MCP_PROFILES",
    # Agno
    "IntelliContextAgnoModel",
    "IntelliContextPreHook",
    "IntelliContextPostHook",
    "agno_available",
    "create_intellicontext_hooks",
    "get_agno_provider",
    "get_model_name_from_agno",
    "AgnoOptimizationMetrics",
    "optimize_agno_messages",
]
