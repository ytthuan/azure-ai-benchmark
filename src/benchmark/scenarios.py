"""Test scenarios — message sequences for single-turn and multi-turn benchmarks.

Each scenario uses the *same* SYSTEM_PROMPT and TOOLS definitions.  The purpose
is to test whether the LLM chooses the correct behaviour for each type of user
input (e.g. greeting without calling tools, single tool call, parallel calls,
multi-turn conversation).
"""

from __future__ import annotations

import json
from typing import Callable

from benchmark.prompts import SYSTEM_PROMPT, TOOLS

# ---------------------------------------------------------------------------
# Helper to build a messages list with the system prompt pre-filled
# ---------------------------------------------------------------------------


def _sys() -> dict:
    return {"role": "system", "content": SYSTEM_PROMPT}


# ---------------------------------------------------------------------------
# Greeting scenario — simple conversational exchange, no tool calls expected
# ---------------------------------------------------------------------------


def greeting_messages() -> list[dict]:
    """A simple Vietnamese greeting.  The model should respond naturally
    *without* invoking any tools, even though tools are available."""
    return [
        _sys(),
        {
            "role": "user",
            "content": "Xin chào! PayAssist hỗ trợ những dịch vụ gì vậy?",
        },
    ]


# ---------------------------------------------------------------------------
# Single-tool scenario — triggers exactly one tool call
# ---------------------------------------------------------------------------


def single_tool_messages() -> list[dict]:
    """A Vietnamese message requesting an account balance check.

    The user states they are already verified and provides a user ID, so the
    model should call ``check_account_balance`` without calling
    ``verify_user_identity`` first.
    """
    return [
        _sys(),
        {
            "role": "user",
            "content": (
                "Tôi đã xác thực rồi, user ID của tôi là USR-90210. "
                "Vui lòng kiểm tra số dư tài khoản giúp tôi."
            ),
        },
    ]


# ---------------------------------------------------------------------------
# Multi-tool (parallel) scenario — triggers multiple tool calls at once
# ---------------------------------------------------------------------------


def multi_tool_messages() -> list[dict]:
    """A Vietnamese message that should trigger two parallel tool calls:
    ``check_account_balance`` and ``get_recent_transactions``.
    """
    return [
        _sys(),
        {
            "role": "user",
            "content": (
                "User ID: USR-90210. Giúp tôi kiểm tra số dư tài khoản "
                "và liệt kê 5 giao dịch gần nhất."
            ),
        },
    ]


# ---------------------------------------------------------------------------
# Single-turn scenario (original)
# ---------------------------------------------------------------------------


def single_turn_messages() -> list[dict]:
    """A single Vietnamese user message about a transaction status."""
    return [
        _sys(),
        {
            "role": "user",
            "content": (
                "Xin chào, tôi đã thanh toán ngày hôm qua nhưng người bán nói "
                "chưa nhận được tiền. Mã giao dịch là TXN-20260318-XK9F42. "
                "Bạn kiểm tra giúp tôi trạng thái giao dịch này được không?"
            ),
        },
    ]


# ---------------------------------------------------------------------------
# Multi-turn scenario
# ---------------------------------------------------------------------------


def multi_turn_messages() -> list[list[dict]]:
    """Return a list of *turns*.

    Each turn is the full messages list up to that point.  The runner sends
    each turn sequentially, appending the assistant's response (and any
    simulated tool results) before sending the next turn.

    We pre-define the conversation so each run is deterministic in its
    *input*; the model's output will vary.
    """
    turn_1 = [
        _sys(),
        {
            "role": "user",
            "content": (
                "Xin chào, tôi cần hỗ trợ về một giao dịch bị lỗi. "
                "Số điện thoại của tôi là +84-909-123-456."
            ),
        },
    ]

    # After turn 1 the model will likely call verify_user_identity.
    # We simulate the tool response so the conversation can continue.
    turn_2_tool_result = {
        "role": "tool",
        "tool_call_id": "call_placeholder",  # replaced at runtime
        "content": json.dumps(
            {
                "status": "verified",
                "user_id": "USR-90210",
                "name": "Alex Johnson",
            }
        ),
    }

    turn_2_user = {
        "role": "user",
        "content": (
            "Cảm ơn! Mã giao dịch là TXN-20260315-QW3R78. "
            "Tôi đang thanh toán 1.000.000đ cho CoffeeBean Shop."
        ),
    }

    # After turn 2, model will likely call lookup_transaction.
    turn_3_tool_result = {
        "role": "tool",
        "tool_call_id": "call_placeholder",
        "content": json.dumps(
            {
                "transaction_id": "TXN-20260315-QW3R78",
                "amount": 45.00,
                "currency": "USD",
                "merchant": "CoffeeBean Shop",
                "status": "failed",
                "failure_reason": "insufficient_funds",
                "date": "2026-03-15T14:32:00Z",
            }
        ),
    }

    turn_3_user = {
        "role": "user",
        "content": (
            "À ra vậy, không đủ số dư... Bạn kiểm tra giúp tôi số dư hiện tại "
            "và 5 giao dịch gần nhất được không?"
        ),
    }

    # After turn 3, model will likely call check_account_balance + get_recent_transactions.
    turn_4_tool_results = [
        {
            "role": "tool",
            "tool_call_id": "call_placeholder_balance",
            "content": json.dumps(
                {
                    "user_id": "USR-90210",
                    "balance": 32.15,
                    "currency": "USD",
                }
            ),
        },
        {
            "role": "tool",
            "tool_call_id": "call_placeholder_txns",
            "content": json.dumps(
                {
                    "user_id": "USR-90210",
                    "transactions": [
                        {
                            "id": "TXN-20260315-QW3R78",
                            "amount": -45.00,
                            "status": "failed",
                            "merchant": "CoffeeBean Shop",
                            "date": "2026-03-15",
                        },
                        {
                            "id": "TXN-20260314-LM1234",
                            "amount": -12.50,
                            "status": "completed",
                            "merchant": "Metro Transit",
                            "date": "2026-03-14",
                        },
                        {
                            "id": "TXN-20260313-AB5678",
                            "amount": 200.00,
                            "status": "completed",
                            "merchant": "Payroll Deposit",
                            "date": "2026-03-13",
                        },
                        {
                            "id": "TXN-20260312-CD9012",
                            "amount": -89.99,
                            "status": "completed",
                            "merchant": "ElectroMart",
                            "date": "2026-03-12",
                        },
                        {
                            "id": "TXN-20260311-EF3456",
                            "amount": -25.00,
                            "status": "completed",
                            "merchant": "StreamFlix",
                            "date": "2026-03-11",
                        },
                    ],
                }
            ),
        },
    ]

    turn_4_user = {
        "role": "user",
        "content": (
            "Được rồi. Bạn tạo giúp tôi một ticket hỗ trợ về giao dịch thất "
            "bại này nhé. Tôi muốn ai đó kiểm tra tại sao số dư không cập nhật "
            "sau khi nhận lương. Đánh dấu mức ưu tiên cao giúp tôi."
        ),
    }

    return [
        {
            "messages": turn_1,
            "simulate_tool_results": None,
        },
        {
            "messages_append": [turn_2_user],
            "simulate_tool_results": [turn_2_tool_result],
        },
        {
            "messages_append": [turn_3_user],
            "simulate_tool_results": [turn_3_tool_result],
        },
        {
            "messages_append": [turn_4_user],
            "simulate_tool_results": turn_4_tool_results,
        },
    ]


def get_tools() -> list[dict]:
    """Return tool definitions for the API call."""
    return TOOLS


# ---------------------------------------------------------------------------
# Scenario registry
#
# Maps scenario name → metadata used by the runner to dispatch execution.
#   type         : "single" for one API call, "multi" for sequential turns
#   messages_fn  : callable that returns the messages (or turn specs for multi)
# ---------------------------------------------------------------------------

ScenarioSpec = dict[str, str | Callable]

SCENARIO_REGISTRY: dict[str, ScenarioSpec] = {
    "greeting": {
        "type": "single",
        "messages_fn": greeting_messages,
    },
    "single_tool": {
        "type": "single",
        "messages_fn": single_tool_messages,
    },
    "multi_tool": {
        "type": "single",
        "messages_fn": multi_tool_messages,
    },
    "single_turn": {
        "type": "single",
        "messages_fn": single_turn_messages,
    },
    "multi_turn": {
        "type": "multi",
        "messages_fn": multi_turn_messages,
    },
}
