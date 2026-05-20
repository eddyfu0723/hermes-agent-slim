"""Shim for tool discovery. Registers `computer_use` with tools.registry.

The real implementation previously lived in the `tools/computer_use/` package,
which has been removed in this slim build. This stub prevents fatal import
errors during module loading.
"""

from __future__ import annotations

# The tools/computer_use/ package has been removed.
# All computer_use imports are disabled to prevent ImportError at load time.

__all__: list[str] = []
