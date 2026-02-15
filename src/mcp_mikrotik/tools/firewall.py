"""Firewall management tools for Mikrotik RouterOS."""

from typing import Any, List
from mcp.types import Tool, TextContent

from .formatters import format_firewall_rules
from ..validators import Validator
from ..constants import Endpoint
from ..exceptions import ValidationError


# Tool definitions
FIREWALL_TOOLS = [
    Tool(
        name="get_firewall_rules",
        description="Get firewall filter rules",
        inputSchema={
            "type": "object",
            "properties": {
                "chain": {
                    "type": "string",
                    "description": "Filter by chain (input/forward/output). Leave empty for all chains."
                }
            },
            "required": []
        }
    ),
    Tool(
        name="add_firewall_rule",
        description="Add a new firewall filter rule",
        inputSchema={
            "type": "object",
            "properties": {
                "chain": {
                    "type": "string",
                    "description": "Firewall chain (input/forward/output)",
                    "enum": ["input", "forward", "output"]
                },
                "action": {
                    "type": "string",
                    "description": "Action to take",
                    "enum": ["accept", "drop", "reject"]
                },
                "protocol": {
                    "type": "string",
                    "description": "Protocol (tcp/udp/icmp). Optional."
                },
                "src_address": {
                    "type": "string",
                    "description": "Source IP address or subnet. Optional."
                },
                "dst_address": {
                    "type": "string",
                    "description": "Destination IP address or subnet. Optional."
                },
                "dst_port": {
                    "type": "string",
                    "description": "Destination port or port range. Optional."
                },
                "comment": {
                    "type": "string",
                    "description": "Rule comment/description. Optional."
                }
            },
            "required": ["chain", "action"]
        }
    ),
    Tool(
        name="delete_firewall_rule",
        description="Delete a firewall filter rule by ID",
        inputSchema={
            "type": "object",
            "properties": {
                "rule_id": {
                    "type": "string",
                    "description": "The .id of the firewall rule to delete (e.g., '*1' or the full ID)"
                }
            },
            "required": ["rule_id"]
        }
    ),
    Tool(
        name="toggle_firewall_rule",
        description="Enable or disable a firewall filter rule by ID",
        inputSchema={
            "type": "object",
            "properties": {
                "rule_id": {
                    "type": "string",
                    "description": "The .id of the firewall rule to toggle"
                },
                "enable": {
                    "type": "boolean",
                    "description": "True to enable, False to disable"
                }
            },
            "required": ["rule_id", "enable"]
        }
    ),
]


async def handle_firewall_tool(name: str, arguments: Any, client) -> List[TextContent]:
    """Handle firewall tool calls with validation and proper error handling."""

    try:
        if name == "get_firewall_rules":
            result = await client.get_firewall_filter()
            chain = arguments.get("chain")
            if chain:
                # Validate chain if provided
                Validator.validate_chain(chain)
                result = [r for r in result if r.get("chain") == chain]
            return [TextContent(
                type="text",
                text=format_firewall_rules(result)
            )]

        elif name == "add_firewall_rule":
            # Validate inputs before sending to API
            chain = Validator.validate_chain(arguments["chain"])
            action = Validator.validate_action(arguments["action"])

            # Build rule data
            rule_data = {
                "chain": chain,
                "action": action
            }

            # Validate and add optional fields
            if "protocol" in arguments and arguments["protocol"]:
                rule_data["protocol"] = Validator.validate_protocol(arguments["protocol"])

            if "src_address" in arguments and arguments["src_address"]:
                rule_data["src-address"] = Validator.validate_ip_address(arguments["src_address"])

            if "dst_address" in arguments and arguments["dst_address"]:
                rule_data["dst-address"] = Validator.validate_ip_address(arguments["dst_address"])

            if "dst_port" in arguments and arguments["dst_port"]:
                rule_data["dst-port"] = Validator.validate_port(arguments["dst_port"])

            if "comment" in arguments and arguments["comment"]:
                rule_data["comment"] = Validator.sanitize_string(arguments["comment"])

            # Use constant for endpoint
            result = await client.post(f"{Endpoint.FIREWALL_FILTER}/add", rule_data)
            return [TextContent(
                type="text",
                text=f"✅ Firewall rule added successfully!\n\nRule ID: {result.get('ret', 'N/A')}\nChain: {chain}\nAction: {action}"
            )]

        elif name == "delete_firewall_rule":
            rule_id = arguments["rule_id"]
            # Use constant for endpoint
            await client.delete(f"{Endpoint.FIREWALL_FILTER}/{rule_id}")
            return [TextContent(
                type="text",
                text=f"✅ Firewall rule {rule_id} deleted successfully!"
            )]

        elif name == "toggle_firewall_rule":
            rule_id = arguments["rule_id"]
            enable = arguments["enable"]

            update_data = {"disabled": "false" if enable else "true"}
            # Use constant for endpoint
            await client.patch(f"{Endpoint.FIREWALL_FILTER}/{rule_id}", update_data)

            status = "enabled" if enable else "disabled"
            return [TextContent(
                type="text",
                text=f"✅ Firewall rule {rule_id} {status} successfully!"
            )]

        else:
            return [TextContent(
                type="text",
                text=f"❌ Unknown firewall tool: {name}"
            )]

    except ValidationError as e:
        return [TextContent(
            type="text",
            text=f"❌ Validation Error: {str(e)}"
        )]
    except Exception as e:
        return [TextContent(
            type="text",
            text=f"❌ Error in {name}: {str(e)}"
        )]
