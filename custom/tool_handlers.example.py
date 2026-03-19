"""Example tool call handler for custom benchmarks.

Copy this file to ``tool_handlers.py`` (same folder) and modify the
``handle_tool_call`` function to return simulated results for your tools.

The function is called during multi-turn scenarios whenever the model decides
to invoke a tool.  The returned dict is serialized to JSON and sent back to
the model as the tool result.
"""

from __future__ import annotations


def handle_tool_call(name: str, arguments: dict) -> dict:
    """Handle a tool call and return a simulated result.

    Args:
        name: The tool name the model invoked (e.g. "lookup_order").
        arguments: The parsed arguments dict from the model's tool call.

    Returns:
        A dict that will be JSON-serialized as the tool result content.
    """
    if name == "lookup_order":
        order_id = arguments.get("order_id", "UNKNOWN")
        return {
            "order_id": order_id,
            "status": "shipped",
            "items": [
                {"name": "Wireless Mouse", "qty": 1, "price": 29.99},
                {"name": "USB-C Hub", "qty": 1, "price": 45.00},
            ],
            "shipping": {
                "carrier": "VNPost",
                "tracking": "VN123456789",
                "estimated_delivery": "2026-03-22",
            },
        }

    if name == "check_warranty":
        serial = arguments.get("serial_number", "UNKNOWN")
        return {
            "serial_number": serial,
            "product": "Wireless Mouse",
            "warranty_status": "active",
            "expires": "2027-06-15",
        }

    # Fallback for unknown tools
    return {"error": f"Unknown tool: {name}"}
