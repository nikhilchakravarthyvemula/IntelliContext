"""
IntelliContext - The Context Optimization Layer for LLM Applications.

Cut your LLM costs by 50-90% without losing accuracy.

IntelliContext wraps LLM clients to provide:
- Smart compression of tool outputs (keeps errors, anomalies, relevant items)
- Cache-aligned prefix optimization for better provider cache hits
- Rolling window token management for long conversations
- Full streaming support with zero accuracy loss

Quick Start:

    from intellicontext import IntelliContextClient, OpenAIProvider
    from openai import OpenAI

    # Wrap your existing client
    client = IntelliContextClient(
        original_client=OpenAI(),
        provider=OpenAIProvider(),
        default_mode="optimize",
    )

    # Use exactly like the original client
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "user", "content": "Hello!"},
        ],
    )

    # Check savings
    stats = client.get_stats()
    print(f"Tokens saved: {stats['session']['tokens_saved_total']}")

Verify It's Working:

    # Validate configuration
    result = client.validate_setup()
    if not result["valid"]:
        print("Issues:", result)

    # Enable logging to see what's happening
    import logging
    logging.basicConfig(level=logging.INFO)
    # INFO:intellicontext.transforms.pipeline:Pipeline complete: 45000 -> 4500 tokens

Simulate Before Sending:

    plan = client.chat.completions.simulate(
        model="gpt-4o",
        messages=large_messages,
    )
    print(f"Would save {plan.tokens_saved} tokens")
    print(f"Transforms: {plan.transforms}")

Error Handling:

    from intellicontext import IntelliContextError, ConfigurationError, ProviderError

    try:
        response = client.chat.completions.create(...)
    except ConfigurationError as e:
        print(f"Config issue: {e.details}")
    except IntelliContextError as e:
        print(f"IntelliContext error: {e}")

For more examples, see https://github.com/intellicontext-sdk/intellicontext/tree/main/examples
"""

from __future__ import annotations

from importlib import import_module
from typing import Any

from ._ort import ensure_ort_dylib_pinned
from ._version import __version__  # noqa: F401

# Must run before anything can import `intellicontext._core`: on Windows the
# Rust core resolves onnxruntime.dll at runtime (ort load-dynamic), and
# the bare DLL search lands on the Windows ML System32 build, which
# deadlocks ort session init (Win11 24H2+). Windows-gated, idempotent,
# ~microseconds. See `intellicontext/_ort.py` for the full story.
ensure_ort_dylib_pinned()

from .compress import CompressConfig, CompressResult, compress, compress_spreadsheet  # noqa: E402

# Keep a real callable bound for the one-function compression API so
# `from intellicontext import compress` is never shadowed by the submodule object.

__all__ = [
    # Main client
    "IntelliContextClient",
    # Providers
    "Provider",
    "TokenCounter",
    "OpenAIProvider",
    "AnthropicProvider",
    # Exceptions
    "IntelliContextError",
    "ConfigurationError",
    "ProviderError",
    "StorageError",
    "CompressionError",
    "TokenizationError",
    "CacheError",
    "ValidationError",
    "TransformError",
    # Config
    "IntelliContextConfig",
    "IntelliContextMode",
    "SmartCrusherConfig",
    "CacheAlignerConfig",
    "CacheOptimizerConfig",
    "RelevanceScorerConfig",
    # Data models
    "Block",
    "CachePrefixMetrics",
    "DiffArtifact",
    "RequestMetrics",
    "SimulationResult",
    "TransformDiff",
    "TransformResult",
    "WasteSignals",
    # Transforms
    "SmartCrusher",
    "CacheAligner",
    "TransformPipeline",
    # Cache optimizers
    "BaseCacheOptimizer",
    "CacheConfig",
    "CacheMetrics",
    "CacheResult",
    "CacheStrategy",
    "OptimizationContext",
    "CacheOptimizerRegistry",
    "AnthropicCacheOptimizer",
    "OpenAICacheOptimizer",
    "GoogleCacheOptimizer",
    "SemanticCache",
    "SemanticCacheLayer",
    # Relevance scoring - BM25 always available, embeddings require sentence-transformers
    "RelevanceScore",
    "RelevanceScorer",
    "BM25Scorer",
    "EmbeddingScorer",
    "HybridScorer",
    "create_scorer",
    "embedding_available",
    # Utilities
    "Tokenizer",
    "count_tokens_text",
    "count_tokens_messages",
    "generate_report",
    # Observability
    "IntelliContextOtelMetrics",
    "IntelliContextTracer",
    "LangfuseTracingConfig",
    "OTelMetricsConfig",
    "configure_otel_metrics",
    "configure_langfuse_tracing",
    "get_intellicontext_tracer",
    "get_langfuse_tracing_status",
    "get_otel_metrics",
    "get_otel_metrics_status",
    "reset_intellicontext_tracing",
    "reset_otel_metrics",
    # Memory - optional hierarchical memory system
    "with_memory",  # Main user-facing API
    "Memory",
    "ScopeLevel",
    "HierarchicalMemory",
    "MemoryConfig",
    "EmbedderBackend",
    # One-function compression API
    "compress",
    "compress_spreadsheet",
    "CompressConfig",
    "CompressResult",
    # Hooks
    "CompressionHooks",
    "CompressContext",
    "CompressEvent",
    # Canonical pipeline
    "PipelineStage",
    "PipelineEvent",
    "PipelineExtensionManager",
    "CANONICAL_PIPELINE_STAGES",
    # Shared context for multi-agent workflows
    "SharedContext",
]

# Keep package-level imports lightweight so `import intellicontext` does not eagerly
# load provider SDKs, ML stacks, or optional proxy/runtime integrations.
_LAZY_EXPORTS: dict[str, tuple[str, str]] = {
    # Main client
    "IntelliContextClient": ("intellicontext.client", "IntelliContextClient"),
    # Providers
    "Provider": ("intellicontext.providers", "Provider"),
    "TokenCounter": ("intellicontext.providers", "TokenCounter"),
    "OpenAIProvider": ("intellicontext.providers", "OpenAIProvider"),
    "AnthropicProvider": ("intellicontext.providers", "AnthropicProvider"),
    # Exceptions
    "IntelliContextError": ("intellicontext.exceptions", "IntelliContextError"),
    "ConfigurationError": ("intellicontext.exceptions", "ConfigurationError"),
    "ProviderError": ("intellicontext.exceptions", "ProviderError"),
    "StorageError": ("intellicontext.exceptions", "StorageError"),
    "CompressionError": ("intellicontext.exceptions", "CompressionError"),
    "TokenizationError": ("intellicontext.exceptions", "TokenizationError"),
    "CacheError": ("intellicontext.exceptions", "CacheError"),
    "ValidationError": ("intellicontext.exceptions", "ValidationError"),
    "TransformError": ("intellicontext.exceptions", "TransformError"),
    # Config
    "IntelliContextConfig": ("intellicontext.config", "IntelliContextConfig"),
    "IntelliContextMode": ("intellicontext.config", "IntelliContextMode"),
    "SmartCrusherConfig": ("intellicontext.config", "SmartCrusherConfig"),
    "CacheAlignerConfig": ("intellicontext.config", "CacheAlignerConfig"),
    "CacheOptimizerConfig": ("intellicontext.config", "CacheOptimizerConfig"),
    "RelevanceScorerConfig": ("intellicontext.config", "RelevanceScorerConfig"),
    # Data models
    "Block": ("intellicontext.config", "Block"),
    "CachePrefixMetrics": ("intellicontext.config", "CachePrefixMetrics"),
    "DiffArtifact": ("intellicontext.config", "DiffArtifact"),
    "RequestMetrics": ("intellicontext.config", "RequestMetrics"),
    "SimulationResult": ("intellicontext.config", "SimulationResult"),
    "TransformDiff": ("intellicontext.config", "TransformDiff"),
    "TransformResult": ("intellicontext.config", "TransformResult"),
    "WasteSignals": ("intellicontext.config", "WasteSignals"),
    # Transforms
    "SmartCrusher": ("intellicontext.transforms", "SmartCrusher"),
    "CacheAligner": ("intellicontext.transforms", "CacheAligner"),
    "TransformPipeline": ("intellicontext.transforms", "TransformPipeline"),
    # Cache optimizers
    "BaseCacheOptimizer": ("intellicontext.cache", "BaseCacheOptimizer"),
    "CacheConfig": ("intellicontext.cache", "CacheConfig"),
    "CacheMetrics": ("intellicontext.cache", "CacheMetrics"),
    "CacheResult": ("intellicontext.cache", "CacheResult"),
    "CacheStrategy": ("intellicontext.cache", "CacheStrategy"),
    "OptimizationContext": ("intellicontext.cache", "OptimizationContext"),
    "CacheOptimizerRegistry": ("intellicontext.cache", "CacheOptimizerRegistry"),
    "AnthropicCacheOptimizer": ("intellicontext.cache", "AnthropicCacheOptimizer"),
    "OpenAICacheOptimizer": ("intellicontext.cache", "OpenAICacheOptimizer"),
    "GoogleCacheOptimizer": ("intellicontext.cache", "GoogleCacheOptimizer"),
    "SemanticCache": ("intellicontext.cache", "SemanticCache"),
    "SemanticCacheLayer": ("intellicontext.cache", "SemanticCacheLayer"),
    # Relevance scoring
    "RelevanceScore": ("intellicontext.relevance", "RelevanceScore"),
    "RelevanceScorer": ("intellicontext.relevance", "RelevanceScorer"),
    "BM25Scorer": ("intellicontext.relevance", "BM25Scorer"),
    "EmbeddingScorer": ("intellicontext.relevance", "EmbeddingScorer"),
    "HybridScorer": ("intellicontext.relevance", "HybridScorer"),
    "create_scorer": ("intellicontext.relevance", "create_scorer"),
    "embedding_available": ("intellicontext.relevance", "embedding_available"),
    # Utilities
    "Tokenizer": ("intellicontext.tokenizer", "Tokenizer"),
    "count_tokens_text": ("intellicontext.tokenizer", "count_tokens_text"),
    "count_tokens_messages": ("intellicontext.tokenizer", "count_tokens_messages"),
    "generate_report": ("intellicontext.reporting", "generate_report"),
    # Observability
    "IntelliContextOtelMetrics": ("intellicontext.observability", "IntelliContextOtelMetrics"),
    "IntelliContextTracer": ("intellicontext.observability", "IntelliContextTracer"),
    "LangfuseTracingConfig": ("intellicontext.observability", "LangfuseTracingConfig"),
    "OTelMetricsConfig": ("intellicontext.observability", "OTelMetricsConfig"),
    "configure_otel_metrics": ("intellicontext.observability", "configure_otel_metrics"),
    "configure_langfuse_tracing": ("intellicontext.observability", "configure_langfuse_tracing"),
    "get_intellicontext_tracer": ("intellicontext.observability", "get_intellicontext_tracer"),
    "get_langfuse_tracing_status": ("intellicontext.observability", "get_langfuse_tracing_status"),
    "get_otel_metrics": ("intellicontext.observability", "get_otel_metrics"),
    "get_otel_metrics_status": ("intellicontext.observability", "get_otel_metrics_status"),
    "reset_intellicontext_tracing": ("intellicontext.observability", "reset_intellicontext_tracing"),
    "reset_otel_metrics": ("intellicontext.observability", "reset_otel_metrics"),
    # One-function API
    "compress": ("intellicontext.compress", "compress"),
    "compress_spreadsheet": ("intellicontext.compress", "compress_spreadsheet"),
    # Hooks
    "CompressionHooks": ("intellicontext.hooks", "CompressionHooks"),
    "CompressContext": ("intellicontext.hooks", "CompressContext"),
    "CompressEvent": ("intellicontext.hooks", "CompressEvent"),
    # Canonical pipeline
    "PipelineStage": ("intellicontext.pipeline", "PipelineStage"),
    "PipelineEvent": ("intellicontext.pipeline", "PipelineEvent"),
    "PipelineExtensionManager": ("intellicontext.pipeline", "PipelineExtensionManager"),
    "CANONICAL_PIPELINE_STAGES": ("intellicontext.pipeline", "CANONICAL_PIPELINE_STAGES"),
    # Shared context
    "SharedContext": ("intellicontext.shared_context", "SharedContext"),
}

# Memory remains optional and preserves the long-standing behavior of exposing
# `None` when the extra dependencies are not installed.
_OPTIONAL_EXPORTS = {
    "with_memory": ("intellicontext.memory", "with_memory"),
    "Memory": ("intellicontext.memory", "Memory"),
    "ScopeLevel": ("intellicontext.memory", "ScopeLevel"),
    "HierarchicalMemory": ("intellicontext.memory", "HierarchicalMemory"),
    "MemoryConfig": ("intellicontext.memory", "MemoryConfig"),
    "EmbedderBackend": ("intellicontext.memory", "EmbedderBackend"),
}


def __getattr__(name: str) -> Any:
    """Resolve package exports lazily while preserving legacy import paths."""
    module_attr = _LAZY_EXPORTS.get(name)
    if module_attr is not None:
        module_name, attr_name = module_attr
        value = getattr(import_module(module_name), attr_name)
        globals()[name] = value
        return value

    optional_module_attr = _OPTIONAL_EXPORTS.get(name)
    if optional_module_attr is not None:
        module_name, attr_name = optional_module_attr
        try:
            value = getattr(import_module(module_name), attr_name)
        except ImportError:
            value = None
        globals()[name] = value
        return value

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
