"""Evaluation runners for different scenarios."""

from intellicontext.evals.runners.before_after import BeforeAfterRunner
from intellicontext.evals.runners.compression_only import CompressionOnlyRunner

__all__ = ["BeforeAfterRunner", "CompressionOnlyRunner"]
