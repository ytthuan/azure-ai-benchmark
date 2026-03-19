"""Logging configuration for the benchmark suite.

Sets up console (INFO) and file (DEBUG) handlers, and installs a filter that
redacts sensitive values (API keys, bearer tokens) from all log records.
"""

from __future__ import annotations

import logging
import re
from pathlib import Path

# ---------------------------------------------------------------------------
# Redaction filter
# ---------------------------------------------------------------------------

# Patterns that match sensitive header values in log messages.
_REDACT_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"(api[_-]key\s*[:=]\s*)\S+", re.IGNORECASE),
    re.compile(r"(Authorization:\s*Bearer\s+)\S+", re.IGNORECASE),
    re.compile(r"(Bearer\s+)\S+", re.IGNORECASE),
]

_REDACT_LITERALS: list[str] = []


def register_redact_literal(value: str) -> None:
    """Register a literal string that should be redacted from all log output."""
    if value and value not in _REDACT_LITERALS:
        _REDACT_LITERALS.append(value)


def redact(text: str) -> str:
    """Remove sensitive tokens from *text*."""
    for pattern in _REDACT_PATTERNS:
        text = pattern.sub(r"\g<1>[REDACTED]", text)
    for literal in _REDACT_LITERALS:
        if literal in text:
            text = text.replace(literal, "[REDACTED]")
    return text


class _RedactFilter(logging.Filter):
    """Logging filter that scrubs sensitive data from log records."""

    def filter(self, record: logging.LogRecord) -> bool:
        if record.msg and isinstance(record.msg, str):
            record.msg = redact(record.msg)
        if record.args:
            if isinstance(record.args, dict):
                record.args = {
                    k: redact(str(v)) if isinstance(v, str) else v
                    for k, v in record.args.items()
                }
            elif isinstance(record.args, tuple):
                record.args = tuple(
                    redact(str(a)) if isinstance(a, str) else a for a in record.args
                )
        return True


# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------

_LOG_FORMAT_CONSOLE = "%(asctime)s %(levelname)-5s %(message)s"
_LOG_FORMAT_FILE = "%(asctime)s %(levelname)-5s [%(name)s] %(message)s"
_LOG_DATE_FORMAT = "%H:%M:%S"


def setup_logging(
    *,
    log_file: str | Path = "benchmark.log",
    console_level: int = logging.INFO,
    file_level: int = logging.DEBUG,
) -> Path:
    """Configure root logger with console and file handlers.

    Returns the resolved path to the log file.
    """
    log_path = Path(log_file).resolve()
    root = logging.getLogger()
    root.setLevel(logging.DEBUG)

    # Remove any existing handlers (safe for re-runs)
    for handler in root.handlers[:]:
        root.removeHandler(handler)

    # Suppress noisy Azure SDK loggers.  DefaultAzureCredential tries every
    # credential type and logs a full traceback for each one that fails
    # (EnvironmentCredential, ManagedIdentityCredential, SharedTokenCache…).
    # These are expected on local machines and clutter the log.
    for noisy in ("azure", "urllib3", "httpx", "httpcore"):
        logging.getLogger(noisy).setLevel(logging.WARNING)

    redact_filter = _RedactFilter()

    # Console handler
    console = logging.StreamHandler()
    console.setLevel(console_level)
    console.setFormatter(
        logging.Formatter(_LOG_FORMAT_CONSOLE, datefmt=_LOG_DATE_FORMAT)
    )
    console.addFilter(redact_filter)
    root.addHandler(console)

    # File handler
    fh = logging.FileHandler(log_path, mode="w", encoding="utf-8")
    fh.setLevel(file_level)
    fh.setFormatter(logging.Formatter(_LOG_FORMAT_FILE, datefmt=_LOG_DATE_FORMAT))
    fh.addFilter(redact_filter)
    root.addHandler(fh)

    return log_path
