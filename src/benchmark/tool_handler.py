"""Dynamic loader for custom tool-call handlers.

If ``custom/tool_handlers.py`` exists at the project root, this module imports
it and exposes the ``handle_tool_call`` function.  The runner uses this to
generate tool results dynamically in multi-turn scenarios instead of relying on
pre-defined simulated responses.
"""

from __future__ import annotations

import importlib.util
import logging
from pathlib import Path
from typing import Callable

logger = logging.getLogger(__name__)

_CUSTOM_DIR = Path(__file__).resolve().parents[2] / "custom"
_HANDLER_FILE = _CUSTOM_DIR / "tool_handlers.py"

ToolHandlerFn = Callable[[str, dict], dict]

_cached_handler: ToolHandlerFn | None = None
_loaded: bool = False


def load_tool_handler() -> ToolHandlerFn | None:
    """Load ``handle_tool_call`` from ``custom/tool_handlers.py``.

    Returns the handler callable, or ``None`` if the file doesn't exist or
    doesn't define ``handle_tool_call``.  Result is cached after first call.
    """
    global _cached_handler, _loaded  # noqa: PLW0603
    if _loaded:
        return _cached_handler

    _loaded = True

    if not _HANDLER_FILE.is_file():
        logger.debug("No custom/tool_handlers.py found")
        return None

    try:
        spec = importlib.util.spec_from_file_location(
            "custom_tool_handlers", _HANDLER_FILE
        )
        if spec is None or spec.loader is None:
            logger.warning("Could not load spec for %s", _HANDLER_FILE)
            return None

        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        handler = getattr(module, "handle_tool_call", None)
        if handler is None or not callable(handler):
            logger.warning(
                "custom/tool_handlers.py does not define handle_tool_call(name, arguments)"
            )
            return None

        logger.info("Loaded custom tool handler from %s", _HANDLER_FILE)
        _cached_handler = handler
        return _cached_handler

    except Exception:
        logger.exception("Failed to load custom/tool_handlers.py")
        return None


def has_tool_handler() -> bool:
    """Return True if a custom tool handler is available."""
    return load_tool_handler() is not None
