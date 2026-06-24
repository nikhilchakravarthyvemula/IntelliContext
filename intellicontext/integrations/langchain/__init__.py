"""LangChain integration for IntelliContext.

This package provides seamless integration with LangChain, including:
- IntelliContextChatModel: Drop-in wrapper for any LangChain chat model
- IntelliContextChatMessageHistory: Automatic conversation compression
- IntelliContextDocumentCompressor: Relevance-based document filtering
- IntelliContextToolWrapper: Tool output compression for agents
- StreamingMetricsTracker: Token counting during streaming
- IntelliContextLangSmithCallbackHandler: LangSmith trace enrichment
- compress_tool_messages: LangGraph pre-model hook for ToolMessage compression
- create_compress_tool_messages_node: LangGraph node factory

Example:
    from langchain_openai import ChatOpenAI
    from intellicontext.integrations.langchain import IntelliContextChatModel

    # Wrap any LangChain model
    llm = IntelliContextChatModel(ChatOpenAI(model="gpt-4o"))

    # Use like normal - optimization happens automatically
    response = llm.invoke("Hello!")

Install: pip install intellicontext[langchain]
"""

# Agent tool wrapping
from .agents import (
    IntelliContextToolWrapper,
    ToolCompressionMetrics,
    ToolMetricsCollector,
    get_tool_metrics,
    reset_tool_metrics,
    wrap_tools_with_intellicontext,
)

# Core chat model wrapper
from .chat_model import (
    IntelliContextCallbackHandler,
    IntelliContextChatModel,
    IntelliContextRunnable,
    OptimizationMetrics,
    langchain_available,
    optimize_messages,
)

# LangGraph integration
from .langgraph import (
    CompressToolMessagesConfig,
    CompressToolMessagesResult,
    ToolMessageCompressionMetrics,
    compress_tool_messages,
    create_compress_tool_messages_node,
)

# LangSmith integration
from .langsmith import (
    IntelliContextLangSmithCallbackHandler,
    is_langsmith_available,
    is_langsmith_tracing_enabled,
)

# Memory integration
from .memory import IntelliContextChatMessageHistory

# Provider auto-detection
from .providers import (
    detect_provider,
    get_intellicontext_provider,
    get_model_name_from_langchain,
)

# Retriever integration
from .retriever import CompressionMetrics, IntelliContextDocumentCompressor

# Streaming metrics
from .streaming import (
    StreamingMetrics,
    StreamingMetricsCallback,
    StreamingMetricsTracker,
    track_async_streaming_response,
    track_streaming_response,
)

__all__ = [
    # Core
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
    # LangGraph
    "compress_tool_messages",
    "create_compress_tool_messages_node",
    "CompressToolMessagesConfig",
    "CompressToolMessagesResult",
    "ToolMessageCompressionMetrics",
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
]
