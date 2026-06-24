"""MCP (Model Context Protocol) integration for IntelliContext.

This package provides compression utilities for MCP tool results,
helping reduce context usage when tools return large outputs.

Example:
    from intellicontext.integrations.mcp import compress_tool_result

    # Compress large tool output
    result = compress_tool_result(
        tool_name="search",
        result=large_json_result,
        max_chars=5000,
    )
"""

from .server import (
    DEFAULT_MCP_PROFILES,
    IntelliContextMCPClientWrapper,
    IntelliContextMCPCompressor,
    MCPCompressionResult,
    MCPToolProfile,
    compress_tool_result,
    compress_tool_result_with_metrics,
    create_intellicontext_mcp_proxy,
)

__all__ = [
    "IntelliContextMCPCompressor",
    "IntelliContextMCPClientWrapper",
    "MCPCompressionResult",
    "MCPToolProfile",
    "compress_tool_result",
    "compress_tool_result_with_metrics",
    "create_intellicontext_mcp_proxy",
    "DEFAULT_MCP_PROFILES",
]
