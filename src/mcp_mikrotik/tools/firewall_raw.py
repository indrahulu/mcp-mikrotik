"""Firewall Raw management tools for Mikrotik RouterOS."""

from typing import Optional
from mcp.types import Tool, TextContent
from ..mikrotik_client import MikrotikClient

# Tool definitions
FIREWALL_RAW_TOOLS = [
    Tool(
        name="get_raw_rules",
        description="Get raw rules from firewall (processed before connection tracking). Can filter by chain.",
        inputSchema={
            "type": "object",
            "properties": {
                "chain": {"type": "string", "description": "Optional filter by chain (prerouting/output)"}
            }
        }
    ),
    Tool(
        name="add_raw_rule",
        description="Add a new raw rule (processed before connection tracking)",
        inputSchema={
            "type": "object",
            "properties": {
                "chain": {"type": "string", "description": "Chain (prerouting/output)"},
                "action": {"type": "string", "description": "Action (accept/drop/notrack/jump)"},
                "src_address": {"type": "string", "description": "Source IP address or subnet"},
                "dst_address": {"type": "string", "description": "Destination IP address or subnet"},
                "protocol": {"type": "string", "description": "Protocol (tcp/udp/icmp)"},
                "src_port": {"type": "string", "description": "Source port"},
                "dst_port": {"type": "string", "description": "Destination port"},
                "in_interface": {"type": "string", "description": "Input interface"},
                "comment": {"type": "string", "description": "Rule comment"}
            },
            "required": ["chain", "action"]
        }
    ),
    Tool(
        name="delete_raw_rule",
        description="Delete a raw rule by ID",
        inputSchema={
            "type": "object",
            "properties": {
                "rule_id": {"type": "string", "description": "Raw rule ID to delete (e.g., *A)"}
            },
            "required": ["rule_id"]
        }
    ),
    Tool(
        name="toggle_raw_rule",
        description="Enable or disable a raw rule",
        inputSchema={
            "type": "object",
            "properties": {
                "rule_id": {"type": "string", "description": "Raw rule ID to toggle (e.g., *A)"},
                "enable": {"type": "boolean", "description": "True to enable, False to disable", "default": True}
            },
            "required": ["rule_id"]
        }
    )
]


async def get_raw_rules(client: MikrotikClient, chain: Optional[str] = None) -> str:
    """
    Get raw rules from Mikrotik router.
    
    Args:
        client: Mikrotik client instance
        chain: Optional filter by chain (prerouting/output)
        
    Returns:
        Formatted raw rules information
    """
    try:
        rules = await client.get("/ip/firewall/raw")
        
        if chain:
            rules = [r for r in rules if r.get("chain") == chain]
        
        if not rules:
            return f"No raw rules found{f' for chain {chain}' if chain else ''}."
        
        output = [f"Raw Rules ({len(rules)} total):\n"]
        
        for rule in rules:
            rule_id = rule.get(".id", "N/A")
            chain_name = rule.get("chain", "N/A")
            action = rule.get("action", "N/A")
            protocol = rule.get("protocol", "any")
            src_addr = rule.get("src-address", "any")
            dst_addr = rule.get("dst-address", "any")
            src_port = rule.get("src-port", "any")
            dst_port = rule.get("dst-port", "any")
            in_iface = rule.get("in-interface", "any")
            disabled = rule.get("disabled", "false")
            comment = rule.get("comment", "")
            
            status = "DISABLED" if disabled in ["true", True] else "ACTIVE"
            
            output.append(f"ID: {rule_id} [{status}]")
            output.append(f"  Chain: {chain_name}")
            output.append(f"  Action: {action}")
            output.append(f"  Protocol: {protocol}")
            output.append(f"  Src Address: {src_addr}")
            output.append(f"  Dst Address: {dst_addr}")
            if src_port != "any":
                output.append(f"  Src Port: {src_port}")
            if dst_port != "any":
                output.append(f"  Dst Port: {dst_port}")
            if in_iface != "any":
                output.append(f"  In Interface: {in_iface}")
            if comment:
                output.append(f"  Comment: {comment}")
            output.append("")
        
        return "\n".join(output)
        
    except Exception as e:
        return f"Error getting raw rules: {str(e)}"


async def add_raw_rule(
    client: MikrotikClient,
    chain: str,
    action: str,
    src_address: Optional[str] = None,
    dst_address: Optional[str] = None,
    protocol: Optional[str] = None,
    src_port: Optional[str] = None,
    dst_port: Optional[str] = None,
    in_interface: Optional[str] = None,
    comment: Optional[str] = None
) -> str:
    """
    Add a new raw rule.
    
    Raw rules are processed before connection tracking, useful for:
    - Reducing load by dropping packets early
    - Bypassing connection tracking for specific traffic
    - Advanced packet filtering
    
    Args:
        client: Mikrotik client instance
        chain: Chain (prerouting/output)
        action: Action (accept/drop/notrack/jump)
        src_address: Source IP address or subnet
        dst_address: Destination IP address or subnet
        protocol: Protocol (tcp/udp/icmp)
        src_port: Source port
        dst_port: Destination port
        in_interface: Input interface
        comment: Rule comment
        
    Returns:
        Success message with rule ID
    """
    try:
        data = {
            "chain": chain,
            "action": action
        }
        
        if src_address:
            data["src-address"] = src_address
        if dst_address:
            data["dst-address"] = dst_address
        if protocol:
            data["protocol"] = protocol
        if src_port:
            data["src-port"] = src_port
        if dst_port:
            data["dst-port"] = dst_port
        if in_interface:
            data["in-interface"] = in_interface
        if comment:
            data["comment"] = comment
        
        result = await client.post("/ip/firewall/raw/add", data)
        rule_id = result.get("ret", "unknown")
        
        return f"Raw rule added successfully with ID: {rule_id}"
        
    except Exception as e:
        return f"Error adding raw rule: {str(e)}"


async def delete_raw_rule(client: MikrotikClient, rule_id: str) -> str:
    """
    Delete a raw rule by ID.
    
    Args:
        client: Mikrotik client instance
        rule_id: Raw rule ID to delete (e.g., "*A")
        
    Returns:
        Success or error message
    """
    try:
        await client.delete(f"/ip/firewall/raw/{rule_id}")
        return f"Raw rule {rule_id} deleted successfully."
    except Exception as e:
        return f"Error deleting raw rule: {str(e)}"


async def toggle_raw_rule(client: MikrotikClient, rule_id: str, enable: bool = True) -> str:
    """
    Enable or disable a raw rule.
    
    Args:
        client: Mikrotik client instance
        rule_id: Raw rule ID to toggle (e.g., "*A")
        enable: True to enable, False to disable
        
    Returns:
        Success or error message
    """
    try:
        data = {"disabled": "false" if enable else "true"}
        await client.patch(f"/ip/firewall/raw/{rule_id}", data)
        
        action = "enabled" if enable else "disabled"
        return f"Raw rule {rule_id} {action} successfully."
    except Exception as e:
        return f"Error toggling raw rule: {str(e)}"


async def handle_firewall_raw_tool(name: str, arguments: dict, client: MikrotikClient) -> list[TextContent]:
    """Handle firewall raw tool calls."""
    from mcp.types import TextContent
    
    if name == "get_raw_rules":
        result = await get_raw_rules(client, arguments.get("chain"))
        return [TextContent(type="text", text=result)]
    elif name == "add_raw_rule":
        result = await add_raw_rule(
            client,
            arguments["chain"],
            arguments["action"],
            arguments.get("src_address"),
            arguments.get("dst_address"),
            arguments.get("protocol"),
            arguments.get("src_port"),
            arguments.get("dst_port"),
            arguments.get("in_interface"),
            arguments.get("comment")
        )
        return [TextContent(type="text", text=result)]
    elif name == "delete_raw_rule":
        result = await delete_raw_rule(client, arguments["rule_id"])
        return [TextContent(type="text", text=result)]
    elif name == "toggle_raw_rule":
        result = await toggle_raw_rule(client, arguments["rule_id"], arguments.get("enable", True))
        return [TextContent(type="text", text=result)]
    else:
        return [TextContent(type="text", text=f"❌ Unknown tool: {name}")]
