"""
Platform adapters for messaging integrations.

Slim version: only API Server (OpenAI-compatible) adapter retained.
"""

from .base import BasePlatformAdapter, MessageEvent, SendResult

__all__ = [
    "BasePlatformAdapter",
    "MessageEvent",
    "SendResult",
]
