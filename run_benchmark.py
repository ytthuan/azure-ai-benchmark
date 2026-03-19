#!/usr/bin/env python3
"""CLI entrypoint — run the Azure AI benchmark suite and generate a report.

Usage:
    python run_benchmark.py

Requires a configured .env file and (for Entra ID tests) an active ``az login``
session.  Produces ``report.md`` (Vietnamese) and ``benchmark.log``.
"""

from __future__ import annotations

import logging
import os
import shutil
import subprocess
import sys
from pathlib import Path

from benchmark.config import (
    AZURE_OPENAI_DEPLOYMENT,
    AZURE_OPENAI_ENDPOINT,
    AZURE_OPENAI_KEY,
    RUNS_PER_TEST,
    build_test_matrix,
)
from benchmark.logging_config import register_redact_literal, setup_logging
from benchmark.report import generate_report
from benchmark.runner import run_all_benchmarks

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Pre-flight checks
# ---------------------------------------------------------------------------


def _preflight() -> bool:
    """Verify that all prerequisites are in place.  Returns True if OK."""
    ok = True
    env_path = Path(__file__).resolve().parent / ".env"

    # 1. .env file
    if not env_path.exists():
        print(
            "ERROR: .env file not found.  Copy .env.example and fill in your credentials:"
        )
        print("  cp .env.example .env")
        ok = False

    # 2. Required env vars
    for var in ("AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_KEY", "AZURE_OPENAI_DEPLOYMENT"):
        val = os.environ.get(var, "")
        if not val or val.startswith("your-"):
            print(f"ERROR: {var} is not set or still has the placeholder value.")
            ok = False

    # 3. Azure CLI (warn only — API key tests still work without it)
    if shutil.which("az"):
        try:
            subprocess.run(
                ["az", "account", "show"],
                capture_output=True,
                check=True,
                timeout=10,
            )
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            print(
                "WARNING: 'az account show' failed — Entra ID tests may fail.  Run 'az login'."
            )
    else:
        print("WARNING: Azure CLI not found — Entra ID tests will fail.")

    return ok


# ---------------------------------------------------------------------------
# Progress callback
# ---------------------------------------------------------------------------


def _progress(test_case, run_number, current, total):
    pct = current / total * 100
    print(
        f"  [{current:>3}/{total}] ({pct:5.1f}%) "
        f"{test_case.label} — run {run_number}/{RUNS_PER_TEST}",
        flush=True,
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    # Register the API key for redaction before any logging happens
    register_redact_literal(AZURE_OPENAI_KEY)

    log_path = setup_logging()

    if not _preflight():
        sys.exit(1)

    # Report which custom files are active
    from benchmark.prompts import is_custom_tools
    from benchmark.tool_handler import has_tool_handler

    custom_dir = Path(__file__).resolve().parent / "custom"
    custom_prompt = (custom_dir / "system_prompt.txt").is_file()
    custom_tools = is_custom_tools()
    custom_handler = has_tool_handler()

    matrix = build_test_matrix()
    total_calls = len(matrix) * RUNS_PER_TEST

    print("=" * 60)
    print("  Azure AI Benchmark")
    print("=" * 60)
    print(f"  Endpoint:   {AZURE_OPENAI_ENDPOINT}")
    print(f"  Deployment: {AZURE_OPENAI_DEPLOYMENT}")
    print(f"  Runs/test:  {RUNS_PER_TEST}")
    print(f"  Test cases: {len(matrix)}")
    print(f"  Total runs: {total_calls}")
    print(f"  Log file:   {log_path}")
    if custom_prompt or custom_tools or custom_handler:
        print("  Custom:     ", end="")
        parts = []
        if custom_prompt:
            parts.append("prompt")
        if custom_tools:
            parts.append("tools")
        if custom_handler:
            parts.append("handler")
        print(", ".join(parts))
    print("=" * 60)
    print()

    logger.info(
        "Benchmark started: endpoint=%s deployment=%s runs/test=%d cases=%d",
        AZURE_OPENAI_ENDPOINT,
        AZURE_OPENAI_DEPLOYMENT,
        RUNS_PER_TEST,
        len(matrix),
    )

    print("Running benchmarks...\n")
    results = run_all_benchmarks(progress_callback=_progress)

    print("\nGenerating report...")
    report_path = generate_report(results)
    print(f"Report saved to: {report_path.resolve()}")
    print(f"Log saved to:    {log_path}\n")

    # Quick summary
    errors = [r for r in results.runs if r.error]
    successful = [r for r in results.runs if not r.error]
    print(f"Completed: {len(successful)} successful calls, {len(errors)} errors")

    if errors:
        print("\nErrors encountered:")
        for e in errors:
            print(
                f"  - {e.test_case.label} run {e.run_number} turn {e.turn}: {e.error[:100]}"
            )
        sys.exit(1)


if __name__ == "__main__":
    main()
