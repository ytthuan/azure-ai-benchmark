"""Configuration loader and test matrix definition."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# Load .env from project root
_env_path = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(_env_path)

# Keep the full endpoint URL as-is (used as base_url with the OpenAI SDK)
AZURE_OPENAI_ENDPOINT: str = os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/")

AZURE_OPENAI_KEY: str = os.environ["AZURE_OPENAI_KEY"]
AZURE_OPENAI_DEPLOYMENT: str = os.environ["AZURE_OPENAI_DEPLOYMENT"]

RUNS_PER_TEST = 5

AUTH_API_KEY = "api_key"
AUTH_ENTRA_ID = "entra_id"

# Scenarios to include in the benchmark matrix.  Comment out entries to reduce
# the number of API calls.  Each scenario uses the same SYSTEM_PROMPT and TOOLS.
SCENARIOS: list[str] = [
    "greeting",  # Simple greeting — no tool calls expected
    "single_tool",  # One user message → one tool call
    "multi_tool",  # One user message → parallel tool calls
    "single_turn",  # Transaction query (English, may/may not use tools)
    "multi_turn",  # 4-turn conversation with tool calls
]


@dataclass(frozen=True)
class TestCase:
    auth_type: str  # "api_key" or "entra_id"
    stream: bool
    scenario: str  # "single_turn" or "multi_turn"

    @property
    def label(self) -> str:
        stream_label = "stream" if self.stream else "non-stream"
        return f"{self.auth_type} | {stream_label} | {self.scenario}"


def build_test_matrix() -> list[TestCase]:
    """Return all test-case combinations from the configured dimensions."""
    cases: list[TestCase] = []
    for auth in (AUTH_API_KEY, AUTH_ENTRA_ID):
        for stream in (False, True):
            for scenario in SCENARIOS:
                cases.append(TestCase(auth_type=auth, stream=stream, scenario=scenario))
    return cases
