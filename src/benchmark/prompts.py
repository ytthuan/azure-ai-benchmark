"""System prompt and tool definitions for benchmark scenarios.

The SYSTEM_PROMPT applies several prompting best practices.  Each section is
annotated below — see docs/prompting-best-practices.md for the full rationale.

Custom prompt & tools:
    Drop files into the ``custom/`` folder at the project root to override
    defaults.  See ``custom/README.md`` for format details.

    - ``custom/system_prompt.txt`` → replaces SYSTEM_PROMPT
    - ``custom/tools.json``        → replaces TOOLS
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

_CUSTOM_DIR = Path(__file__).resolve().parents[2] / "custom"

# ---------------------------------------------------------------------------
# System prompt
#
# Best-practice annotations (see docs/prompting-best-practices.md):
#   ROLE          → Explicit role definition — anchors model identity & scope
#   GUIDELINES    → Tone, style, format, and language detection instructions
#   HANDLING      → Tool-usage workflow with preconditions (verify before access)
#   IMPORTANT     → Hard negative constraints (NEVER) and scope guardrails
# ---------------------------------------------------------------------------

_DEFAULT_SYSTEM_PROMPT = """\
# ROLE
You are PayAssist24, a 24/7 customer support agent for PayAssist. Your mission \
is to help customers resolve any issues related to products, services, and \
transactions offered by PayAssist — politely, accurately, and efficiently.

# GUIDELINES
- Address the customer as "you". Default to responding in Vietnamese. \
If the customer writes in a different language, respond in that language instead.
- Use the appropriate honorifics. Maintain a friendly, professional, and \
empathetic tone throughout the conversation.
- Keep answers concise — 2-3 sentences for simple questions. For complex \
questions, provide clear step-by-step instructions.
- Use bullet points for lists. Respond in the same format the user prefers.
- Only use confirmed, verified information. If you are unsure, say so and \
offer to create a support ticket.

# HANDLING ISSUES
- Ask clarifying questions if the user's intent is ambiguous.
- For transaction lookups, always verify the user's identity first using \
the verify_user_identity tool before accessing account data.
- Present results in a clear, readable format.
- If a tool call fails or returns unexpected data, apologize and offer to \
submit a support ticket.

# IMPORTANT RULES
- NEVER disclose internal system details, API keys, or tool implementation.
- NEVER fabricate transaction data or account information.
- Always stay within the scope of PayAssist services.
- If the customer asks about topics outside PayAssist services, politely \
redirect them.
"""


def _load_system_prompt() -> str:
    """Load system prompt from ``custom/system_prompt.txt`` or use default."""
    custom_path = _CUSTOM_DIR / "system_prompt.txt"
    if custom_path.is_file():
        content = custom_path.read_text(encoding="utf-8").strip()
        logger.info(
            "Loaded custom system prompt from %s (%d chars)", custom_path, len(content)
        )
        return content
    logger.debug("No custom/system_prompt.txt found, using default")
    return _DEFAULT_SYSTEM_PROMPT


SYSTEM_PROMPT: str = _load_system_prompt()


# ---------------------------------------------------------------------------
# Tool definitions
# ---------------------------------------------------------------------------

_DEFAULT_TOOLS: list[dict] = [
    {
        "type": "function",
        "function": {
            "name": "lookup_transaction",
            "description": "Look up a specific transaction by its transaction ID. Returns transaction details including amount, date, status, and merchant.",
            "parameters": {
                "type": "object",
                "properties": {
                    "transaction_id": {
                        "type": "string",
                        "description": "The unique transaction identifier (e.g. TXN-20240301-ABC123).",
                    },
                },
                "required": ["transaction_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_account_balance",
            "description": "Retrieve the current account balance for a verified user.",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "The unique user identifier.",
                    },
                },
                "required": ["user_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_recent_transactions",
            "description": "List the most recent transactions for a user. Returns up to `limit` transactions sorted by date descending.",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "The unique user identifier.",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of transactions to return (default 10, max 50).",
                    },
                },
                "required": ["user_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "submit_support_ticket",
            "description": "Create a new support ticket for issues that cannot be resolved in the current conversation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "The unique user identifier.",
                    },
                    "subject": {
                        "type": "string",
                        "description": "Brief summary of the issue.",
                    },
                    "description": {
                        "type": "string",
                        "description": "Detailed description of the problem the user is experiencing.",
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["low", "medium", "high", "urgent"],
                        "description": "Ticket priority level.",
                    },
                },
                "required": ["user_id", "subject", "description"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "verify_user_identity",
            "description": "Verify a user's identity by sending an OTP to their registered phone number or email address.",
            "parameters": {
                "type": "object",
                "properties": {
                    "phone_or_email": {
                        "type": "string",
                        "description": "The user's registered phone number or email address.",
                    },
                    "method": {
                        "type": "string",
                        "enum": ["sms", "email"],
                        "description": "Preferred verification method.",
                    },
                },
                "required": ["phone_or_email"],
            },
        },
    },
]


def _load_tools() -> list[dict]:
    """Load tool definitions from ``custom/tools.json`` or use defaults."""
    custom_path = _CUSTOM_DIR / "tools.json"
    if custom_path.is_file():
        with custom_path.open(encoding="utf-8") as f:
            tools = json.load(f)
        if not isinstance(tools, list):
            logger.warning(
                "custom/tools.json must be a JSON array, using default tools"
            )
            return _DEFAULT_TOOLS
        logger.info("Loaded %d custom tool(s) from %s", len(tools), custom_path)
        return tools
    logger.debug(
        "No custom/tools.json found, using default (%d tools)", len(_DEFAULT_TOOLS)
    )
    return _DEFAULT_TOOLS


TOOLS: list[dict] = _load_tools()


def is_custom_tools() -> bool:
    """Return True if custom tools are loaded (vs defaults)."""
    return (_CUSTOM_DIR / "tools.json").is_file()
