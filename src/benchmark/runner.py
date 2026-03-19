"""Core benchmark runner — executes test cases and collects timing metrics."""

from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass, field

from openai import OpenAI

from benchmark.clients import get_client
from benchmark.config import (
    AZURE_OPENAI_DEPLOYMENT,
    RUNS_PER_TEST,
    TestCase,
    build_test_matrix,
)
from benchmark.logging_config import redact
from benchmark.scenarios import SCENARIO_REGISTRY, get_tools
from benchmark.tool_handler import load_tool_handler

logger = logging.getLogger(__name__)


@dataclass
class RunResult:
    """Metrics collected from a single API call."""

    test_case: TestCase
    run_number: int
    turn: int  # 0 for single-turn; 0..N for multi-turn
    elapsed_sec: float
    time_to_first_token_sec: float | None  # only for stream=True
    prompt_tokens: int | None
    completion_tokens: int | None
    total_tokens: int | None
    response_text: str = ""
    error: str | None = None


@dataclass
class BenchmarkResults:
    """Aggregated results from a full benchmark run."""

    runs: list[RunResult] = field(default_factory=list)
    started_at: str = ""
    finished_at: str = ""


# ---------------------------------------------------------------------------
# Low-level call helpers
# ---------------------------------------------------------------------------


def _call_non_stream(
    client: OpenAI,
    messages: list[dict],
    tools: list[dict],
) -> tuple[float, str, dict, list | None]:
    """Make a non-streaming chat completion call.

    Returns (elapsed_sec, response_text, usage_dict, tool_calls).
    """
    logger.debug(
        "API call (non-stream): model=%s, messages=%d, tools=%d",
        AZURE_OPENAI_DEPLOYMENT,
        len(messages),
        len(tools),
    )
    t0 = time.perf_counter()
    response = client.chat.completions.create(
        model=AZURE_OPENAI_DEPLOYMENT,
        messages=messages,
        tools=tools,
        temperature=0.7,
    )
    elapsed = time.perf_counter() - t0

    choice = response.choices[0]
    text = choice.message.content or ""
    usage = {
        "prompt_tokens": response.usage.prompt_tokens if response.usage else None,
        "completion_tokens": response.usage.completion_tokens
        if response.usage
        else None,
        "total_tokens": response.usage.total_tokens if response.usage else None,
    }
    tool_calls = None
    if choice.message.tool_calls:
        tool_calls = [
            {
                "id": tc.id,
                "function": {
                    "name": tc.function.name,
                    "arguments": tc.function.arguments,
                },
            }
            for tc in choice.message.tool_calls
        ]

    tc_names = [tc["function"]["name"] for tc in tool_calls] if tool_calls else []
    logger.debug(
        "API response (non-stream): elapsed=%.3fs, tokens=%s/%s, tool_calls=%s",
        elapsed,
        usage.get("prompt_tokens"),
        usage.get("completion_tokens"),
        tc_names or "none",
    )
    return elapsed, text, usage, tool_calls


def _call_stream(
    client: OpenAI,
    messages: list[dict],
    tools: list[dict],
) -> tuple[float, float | None, str, dict, list | None]:
    """Make a streaming chat completion call.

    Returns (elapsed_sec, ttft_sec, response_text, usage_dict, tool_calls).
    """
    logger.debug(
        "API call (stream): model=%s, messages=%d, tools=%d",
        AZURE_OPENAI_DEPLOYMENT,
        len(messages),
        len(tools),
    )
    t0 = time.perf_counter()
    stream = client.chat.completions.create(
        model=AZURE_OPENAI_DEPLOYMENT,
        messages=messages,
        tools=tools,
        temperature=0.7,
        stream=True,
        stream_options={"include_usage": True},
    )

    ttft: float | None = None
    chunks: list[str] = []
    usage = {"prompt_tokens": None, "completion_tokens": None, "total_tokens": None}
    tool_call_accum: dict[int, dict] = {}

    for chunk in stream:
        if chunk.usage:
            usage["prompt_tokens"] = chunk.usage.prompt_tokens
            usage["completion_tokens"] = chunk.usage.completion_tokens
            usage["total_tokens"] = chunk.usage.total_tokens

        if not chunk.choices:
            continue

        delta = chunk.choices[0].delta
        if delta is None:
            continue

        # Accumulate tool calls from deltas
        if delta.tool_calls:
            for tc_delta in delta.tool_calls:
                idx = tc_delta.index
                if idx not in tool_call_accum:
                    tool_call_accum[idx] = {
                        "id": tc_delta.id or "",
                        "function": {
                            "name": tc_delta.function.name or "",
                            "arguments": "",
                        },
                    }
                else:
                    if tc_delta.id:
                        tool_call_accum[idx]["id"] = tc_delta.id
                    if tc_delta.function and tc_delta.function.name:
                        tool_call_accum[idx]["function"]["name"] = (
                            tc_delta.function.name
                        )
                if tc_delta.function and tc_delta.function.arguments:
                    tool_call_accum[idx]["function"]["arguments"] += (
                        tc_delta.function.arguments
                    )

                if ttft is None:
                    ttft = time.perf_counter() - t0

        if delta.content:
            if ttft is None:
                ttft = time.perf_counter() - t0
            chunks.append(delta.content)

    elapsed = time.perf_counter() - t0
    text = "".join(chunks)
    tool_calls = list(tool_call_accum.values()) if tool_call_accum else None

    tc_names = [tc["function"]["name"] for tc in tool_calls] if tool_calls else []
    logger.debug(
        "API response (stream): elapsed=%.3fs, ttft=%.3fs, tokens=%s/%s, tool_calls=%s",
        elapsed,
        ttft or 0.0,
        usage.get("prompt_tokens"),
        usage.get("completion_tokens"),
        tc_names or "none",
    )
    return elapsed, ttft, text, usage, tool_calls


# ---------------------------------------------------------------------------
# Scenario executors
# ---------------------------------------------------------------------------


def _run_single_turn(
    client: OpenAI,
    test_case: TestCase,
    run_number: int,
    messages_fn: callable,
) -> list[RunResult]:
    """Execute a single-turn scenario and return one RunResult."""
    messages = messages_fn()
    tools = get_tools()

    try:
        if test_case.stream:
            elapsed, ttft, text, usage, _ = _call_stream(client, messages, tools)
        else:
            elapsed, text, usage, _ = _call_non_stream(client, messages, tools)
            ttft = None

        return [
            RunResult(
                test_case=test_case,
                run_number=run_number,
                turn=0,
                elapsed_sec=elapsed,
                time_to_first_token_sec=ttft,
                prompt_tokens=usage.get("prompt_tokens"),
                completion_tokens=usage.get("completion_tokens"),
                total_tokens=usage.get("total_tokens"),
                response_text=text[:200],
            )
        ]
    except Exception as exc:
        logger.exception("Error in single-turn %s run %d", test_case.label, run_number)
        return [
            RunResult(
                test_case=test_case,
                run_number=run_number,
                turn=0,
                elapsed_sec=0,
                time_to_first_token_sec=None,
                prompt_tokens=None,
                completion_tokens=None,
                total_tokens=None,
                error=redact(str(exc)),
            )
        ]


def _run_multi_turn(
    client: OpenAI,
    test_case: TestCase,
    run_number: int,
    messages_fn: callable,
) -> list[RunResult]:
    """Execute a multi-turn scenario over several turns."""
    turns_spec = messages_fn()
    tools = get_tools()
    results: list[RunResult] = []
    messages: list[dict] = []
    handler = load_tool_handler()

    for turn_idx, turn_spec in enumerate(turns_spec):
        # Build up the messages list
        if "messages" in turn_spec:
            messages = list(turn_spec["messages"])
        else:
            # Inject tool results from previous assistant response.
            # If a custom handler exists, use it dynamically; otherwise
            # fall back to the pre-defined simulated results.
            sim_results = turn_spec.get("simulate_tool_results")
            if handler and results:
                _append_handler_results(messages, handler)
            elif sim_results and results:
                _append_tool_results(messages, sim_results)

            for msg in turn_spec.get("messages_append", []):
                messages.append(msg)

        try:
            if test_case.stream:
                elapsed, ttft, text, usage, tool_calls = _call_stream(
                    client, messages, tools
                )
            else:
                elapsed, text, usage, tool_calls = _call_non_stream(
                    client, messages, tools
                )
                ttft = None

            # Append assistant message (with or without tool_calls)
            assistant_msg: dict = {"role": "assistant"}
            if text:
                assistant_msg["content"] = text
            if tool_calls:
                assistant_msg["tool_calls"] = [
                    {
                        "id": tc["id"],
                        "type": "function",
                        "function": {
                            "name": tc["function"]["name"],
                            "arguments": tc["function"]["arguments"],
                        },
                    }
                    for tc in tool_calls
                ]
            messages.append(assistant_msg)

            results.append(
                RunResult(
                    test_case=test_case,
                    run_number=run_number,
                    turn=turn_idx,
                    elapsed_sec=elapsed,
                    time_to_first_token_sec=ttft,
                    prompt_tokens=usage.get("prompt_tokens"),
                    completion_tokens=usage.get("completion_tokens"),
                    total_tokens=usage.get("total_tokens"),
                    response_text=text[:200],
                )
            )

        except Exception as exc:
            logger.exception(
                "Error in multi-turn %s run %d turn %d",
                test_case.label,
                run_number,
                turn_idx,
            )
            results.append(
                RunResult(
                    test_case=test_case,
                    run_number=run_number,
                    turn=turn_idx,
                    elapsed_sec=0,
                    time_to_first_token_sec=None,
                    prompt_tokens=None,
                    completion_tokens=None,
                    total_tokens=None,
                    error=redact(str(exc)),
                )
            )
            break  # Stop this multi-turn run on error

    return results


def _append_tool_results(messages: list[dict], sim_results: list[dict]) -> None:
    """Append simulated tool results, patching tool_call_ids from the last assistant message."""
    last_assistant = None
    for msg in reversed(messages):
        if msg.get("role") == "assistant" and msg.get("tool_calls"):
            last_assistant = msg
            break

    if last_assistant and last_assistant.get("tool_calls"):
        tc_ids = [tc["id"] for tc in last_assistant["tool_calls"]]
        for i, result in enumerate(sim_results):
            patched = dict(result)
            if i < len(tc_ids):
                patched["tool_call_id"] = tc_ids[i]
            messages.append(patched)
    else:
        # No tool calls in last assistant message — append as-is
        for result in sim_results:
            messages.append(result)


def _append_handler_results(messages: list[dict], handler: callable) -> None:
    """Generate tool results dynamically via the custom handler.

    Finds the last assistant message with tool_calls, calls the handler for
    each tool call, and appends the results to the messages list.
    """
    last_assistant = None
    for msg in reversed(messages):
        if msg.get("role") == "assistant" and msg.get("tool_calls"):
            last_assistant = msg
            break

    if not last_assistant or not last_assistant.get("tool_calls"):
        return

    for tc in last_assistant["tool_calls"]:
        tc_id = tc["id"]
        func = tc.get("function", {})
        name = func.get("name", "")
        try:
            arguments = json.loads(func.get("arguments", "{}"))
        except (json.JSONDecodeError, TypeError):
            arguments = {}

        try:
            result = handler(name, arguments)
            logger.debug(
                "Tool handler returned for %s: %s", name, type(result).__name__
            )
        except Exception:
            logger.exception("Tool handler failed for %s", name)
            result = {"error": f"Handler error for tool {name}"}

        messages.append(
            {
                "role": "tool",
                "tool_call_id": tc_id,
                "content": json.dumps(result, ensure_ascii=False),
            }
        )


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------


def run_all_benchmarks(progress_callback=None) -> BenchmarkResults:
    """Execute the full benchmark suite.

    Args:
        progress_callback: Optional callable(test_case, run_number, total_runs)
            invoked before each run for progress reporting.
    """
    results = BenchmarkResults()
    results.started_at = time.strftime("%Y-%m-%d %H:%M:%S %Z")

    test_matrix = build_test_matrix()
    total = len(test_matrix) * RUNS_PER_TEST

    logger.info(
        "Starting benchmark: %d test cases × %d runs = %d total",
        len(test_matrix),
        RUNS_PER_TEST,
        total,
    )
    current = 0

    for test_case in test_matrix:
        client = get_client(test_case.auth_type)
        spec = SCENARIO_REGISTRY[test_case.scenario]
        messages_fn = spec["messages_fn"]

        for run_num in range(1, RUNS_PER_TEST + 1):
            current += 1
            if progress_callback:
                progress_callback(test_case, run_num, current, total)

            if spec["type"] == "multi":
                run_results = _run_multi_turn(client, test_case, run_num, messages_fn)
            else:
                run_results = _run_single_turn(client, test_case, run_num, messages_fn)

            results.runs.extend(run_results)

    results.finished_at = time.strftime("%Y-%m-%d %H:%M:%S %Z")
    logger.info("Benchmark finished at %s", results.finished_at)
    return results
