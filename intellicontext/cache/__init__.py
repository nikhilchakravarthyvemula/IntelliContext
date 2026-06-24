"""IntelliContext Cache Optimization Module.

This module provides a plugin-based architecture for cache optimization
across different LLM providers. Each provider has different caching
mechanisms and this module abstracts those differences.

Provider Caching Differences:
- Anthropic: Explicit cache_control blocks, 90% savings, 5-min TTL
- OpenAI: Automatic prefix caching, 50% savings, no user control
- Google: Separate CachedContent API, 75% savings + storage costs

Usage:
    from intellicontext.cache import CacheOptimizerRegistry, SemanticCacheLayer

    # Get provider-specific optimizer
    optimizer = CacheOptimizerRegistry.get("anthropic")
    result = optimizer.optimize(messages, context)

    # With semantic caching layer
    semantic = SemanticCacheLayer(optimizer, similarity_threshold=0.95)
    result = semantic.process(messages, context)

    # Register custom optimizer
    CacheOptimizerRegistry.register("my-provider", MyOptimizer)
"""

from __future__ import annotations

from importlib import import_module
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    # Expose concrete types to static analysis while keeping runtime imports lazy.
    from intellicontext.cache.anthropic import AnthropicCacheOptimizer  # noqa: F401
    from intellicontext.cache.base import (  # noqa: F401
        BaseCacheOptimizer,
        CacheBreakpoint,
        CacheConfig,
        CacheMetrics,
        CacheOptimizer,
        CacheResult,
        CacheStrategy,
        OptimizationContext,
    )
    from intellicontext.cache.compression_cache import CompressionCache  # noqa: F401
    from intellicontext.cache.dynamic_detector import (  # noqa: F401
        DetectorConfig,
        DynamicCategory,
        DynamicContentDetector,
        DynamicSpan,
        detect_dynamic_content,
    )
    from intellicontext.cache.google import GoogleCacheOptimizer  # noqa: F401
    from intellicontext.cache.openai import OpenAICacheOptimizer  # noqa: F401
    from intellicontext.cache.prefix_tracker import (  # noqa: F401
        FreezeStats,
        PrefixCacheTracker,
        PrefixFreezeConfig,
        SessionTrackerStore,
    )
    from intellicontext.cache.registry import CacheOptimizerRegistry  # noqa: F401
    from intellicontext.cache.semantic import SemanticCache, SemanticCacheLayer  # noqa: F401

__all__ = [
    # Base types
    "BaseCacheOptimizer",
    "CacheBreakpoint",
    "CacheConfig",
    "CacheMetrics",
    "CacheOptimizer",
    "CacheResult",
    "CacheStrategy",
    "OptimizationContext",
    # Dynamic content detection
    "DetectorConfig",
    "DynamicCategory",
    "DynamicContentDetector",
    "DynamicSpan",
    "detect_dynamic_content",
    # Registry
    "CacheOptimizerRegistry",
    # Provider implementations
    "AnthropicCacheOptimizer",
    "OpenAICacheOptimizer",
    "GoogleCacheOptimizer",
    # Semantic caching
    "SemanticCacheLayer",
    "SemanticCache",
    # Compression cache (token intellicontext mode)
    "CompressionCache",
    # Prefix cache tracking
    "PrefixCacheTracker",
    "PrefixFreezeConfig",
    "FreezeStats",
    "SessionTrackerStore",
]

_LAZY_EXPORTS: dict[str, tuple[str, str]] = {
    # Base types
    "BaseCacheOptimizer": ("intellicontext.cache.base", "BaseCacheOptimizer"),
    "CacheBreakpoint": ("intellicontext.cache.base", "CacheBreakpoint"),
    "CacheConfig": ("intellicontext.cache.base", "CacheConfig"),
    "CacheMetrics": ("intellicontext.cache.base", "CacheMetrics"),
    "CacheOptimizer": ("intellicontext.cache.base", "CacheOptimizer"),
    "CacheResult": ("intellicontext.cache.base", "CacheResult"),
    "CacheStrategy": ("intellicontext.cache.base", "CacheStrategy"),
    "OptimizationContext": ("intellicontext.cache.base", "OptimizationContext"),
    # Dynamic content detection
    "DetectorConfig": ("intellicontext.cache.dynamic_detector", "DetectorConfig"),
    "DynamicCategory": ("intellicontext.cache.dynamic_detector", "DynamicCategory"),
    "DynamicContentDetector": ("intellicontext.cache.dynamic_detector", "DynamicContentDetector"),
    "DynamicSpan": ("intellicontext.cache.dynamic_detector", "DynamicSpan"),
    "detect_dynamic_content": ("intellicontext.cache.dynamic_detector", "detect_dynamic_content"),
    # Registry
    "CacheOptimizerRegistry": ("intellicontext.cache.registry", "CacheOptimizerRegistry"),
    # Provider implementations
    "AnthropicCacheOptimizer": ("intellicontext.cache.anthropic", "AnthropicCacheOptimizer"),
    "OpenAICacheOptimizer": ("intellicontext.cache.openai", "OpenAICacheOptimizer"),
    "GoogleCacheOptimizer": ("intellicontext.cache.google", "GoogleCacheOptimizer"),
    # Semantic caching
    "SemanticCacheLayer": ("intellicontext.cache.semantic", "SemanticCacheLayer"),
    "SemanticCache": ("intellicontext.cache.semantic", "SemanticCache"),
    # Compression cache
    "CompressionCache": ("intellicontext.cache.compression_cache", "CompressionCache"),
    # Prefix cache tracking
    "PrefixCacheTracker": ("intellicontext.cache.prefix_tracker", "PrefixCacheTracker"),
    "PrefixFreezeConfig": ("intellicontext.cache.prefix_tracker", "PrefixFreezeConfig"),
    "FreezeStats": ("intellicontext.cache.prefix_tracker", "FreezeStats"),
    "SessionTrackerStore": ("intellicontext.cache.prefix_tracker", "SessionTrackerStore"),
}


def __getattr__(name: str) -> object:
    if name == "__path__":
        raise AttributeError(name)

    try:
        module_name, attr_name = _LAZY_EXPORTS[name]
    except KeyError as exc:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}") from exc

    module = import_module(module_name)
    value = getattr(module, attr_name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
