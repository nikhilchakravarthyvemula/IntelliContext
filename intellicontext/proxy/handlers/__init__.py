"""Handler mixins for IntelliContextProxy.

Each mixin class contains methods extracted from IntelliContextProxy that handle
requests for a specific provider or concern. The mixins rely on IntelliContextProxy's
__init__ for all self.* attributes (duck typing).
"""

from intellicontext.proxy.handlers.anthropic import AnthropicHandlerMixin
from intellicontext.proxy.handlers.batch import BatchHandlerMixin
from intellicontext.proxy.handlers.bedrock import BedrockHandlerMixin
from intellicontext.proxy.handlers.gemini import GeminiHandlerMixin
from intellicontext.proxy.handlers.openai import OpenAIHandlerMixin
from intellicontext.proxy.handlers.streaming import StreamingMixin

__all__ = [
    "AnthropicHandlerMixin",
    "BatchHandlerMixin",
    "BedrockHandlerMixin",
    "GeminiHandlerMixin",
    "OpenAIHandlerMixin",
    "StreamingMixin",
]
