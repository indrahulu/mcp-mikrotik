"""Routing Rules (Policy-Based Routing) management tools for Mikrotik RouterOS."""

from typing import Optional
from mcp.types import Tool, TextContent
from ..mikrotik_client import MikrotikClient

# Tool definitions
ROUTING_RULES_TOOLS = [
    Tool(
        name="get_routing_rules",
        description="Get routing rules (policy-based routing)",
        inputSchema={"type": "object", "properties": {}}
    ),
    Tool(
        name="add_routing_rule",
        description="Add a new routing rule for policy-based routing",
        inputSchema={
            "type": "object",
            "properties": {
                "src_address": {"type": "string", "description": "Source IP address or subnet"},
                "dst_address": {"type": "string", "description": "Destination IP address or subnet"},
                "routing_mark": {"type": "string", "description": "Routing mark to match"},
                "table": {"type": "string", "description": "Routing table to use", "default": "main"},
                "action": {"type": "string", "description": "Action (lookup/unreachable/blackhole)", "default": "lookup"},
                "comment": {"type": "string", "description": "Optional comment"}
            }
        }
    ),
    Tool(
        name="delete_routing_rule",
        description="Delete a routing rule by ID",
        inputSchema={
            "type": "object",
            "properties": {
                "rule_id": {"type": "string", "description": "Routing rule ID to delete (e.g., *A)"}
            },
            "required": ["rule_id"]
        }
    ),
    Tool(
        name="toggle_routing_rule",
        description="Enable or disable a routing rule",
        inputSchema={
            "type": "object",
            "properties": {
                "rule_id": {"type": "string", "description": "Routing rule ID to toggle (e.g., *A)"},
                "enable": {"type": "boolean", "description": "True to enable, False to disable", "default": True}
            },
            "required": ["rule_id"]
        }
    )
]


async def get_routing_rules(client: MikrotikClient) -> str:
    """
    Get routing rules (policy-based routing).
    
    Args:
        client: Mikrotik client instance
        
    Returns:
        Formatted routing rules information
    """
    try:
        rules = await client.get("/routing/rule")
        
        if not rules:
            return "No routing rules found."
        
        output = [f"Routing Rules ({len(rules)}):\n"]
        
        for rule in rules:
            rule_id = rule.get(".id", "N/A")
            src_address = rule.get("src-address", "any")
            dst_address = rule.get("dst-address", "any")
            routing_mark = rule.get("routing-mark", "")
            table = rule.get("table", "main")
            action = rule.get("action", "lookup")
            disabled = rule.get("disabled", "false")
            comment = rule.get("comment", "")
            
            status = "DISABLED" if disabled in ["true", True] else "ACTIVE"
            
            output.append(f"Rule ID: {rule_id} [{status}]")
            output.append(f"  Src Address: {src_address}")
            output.append(f"  Dst Address: {dst_address}")
            if routing_mark:
                output.append(f"  Routing Mark: {routing_mark}")
            output.append(f"  Action: {action}")
            output.append(f"  Table: {table}")
            if comment:
                output.append(f"  Comment: {comment}")
            output.append("")
        
        return "\n".join(output)
        
    except Exception as e:
        return f"Error getting routing rules: {str(e)}"


async def add_routing_rule(
    client: MikrotikClient,
    src_address: Optional[str] = None,
    dst_address: Optional[str] = None,
    routing_mark: Optional[str] = None,
    table: str = "main",
    action: str = "lookup",
    comment: Optional[str] = None
) -> str:
    """
    Add a new routing rule.
    
    Routing rules enable policy-based routing, allowing different routing
    decisions based on packet characteristics.
    
    Args:
        client: Mikrotik client instance
        src_address: Source IP address or subnet
        dst_address: Destination IP address or subnet
        routing_mark: Routing mark to match
        table: Routing table to use
        action: Action (lookup/unreachable/blackhole)
        comment: Optional comment
        
    Returns:
        Success message with rule ID
    """
    try:
        data = {
            "action": action,
            "table": table
        }
        
        if src_address:
            data["src-address"] = src_address
        if dst_address:
            data["dst-address"] = dst_address
        if routing_mark:
            data["routing-mark"] = routing_mark
        if comment:
            data["comment"] = comment
        
        result = await client.post("/routing/rule/add", data)
        rule_id = result.get("ret", "unknown")
        
        return f"Routing rule added successfully with ID: {rule_id}"
        
    except Exception as e:
        return f"Error adding routing rule: {str(e)}"


async def delete_routing_rule(client: MikrotikClient, rule_id: str) -> str:
    """
    Delete a routing rule by ID.
    
    Args:
        client: Mikrotik client instance
        rule_id: Routing rule ID to delete (e.g., "*A")
        
    Returns:
        Success or error message
    """
    try:
        await client.delete(f"/routing/rule/{rule_id}")
        return f"Routing rule {rule_id} deleted successfully."
    except Exception as e:
        return f"Error deleting routing rule: {str(e)}"


async def toggle_routing_rule(client: MikrotikClient, rule_id: str, enable: bool = True) -> str:
    """
    Enable or disable a routing rule.
    
    Args:
        client: Mikrotik client instance
        rule_id: Routing rule ID to toggle (e.g., "*A")
        enable: True to enable, False to disable
        
    Returns:
        Success or error message
    """
    try:
        data = {"disabled": "false" if enable else "true"}
        await client.patch(f"/routing/rule/{rule_id}", data)
        
        action = "enabled" if enable else "disabled"
        return f"Routing rule {rule_id} {action} successfully."
    except Exception as e:
        return f"Error toggling routing rule: {str(e)}"


async def handle_routing_rules_tool(name: str, arguments: dict, client: MikrotikClient) -> list[TextContent]:
    """Handle routing rules tool calls."""
    from mcp.types import TextContent
    
    if name == "get_routing_rules":
        result = await get_routing_rules(client)
        return [TextContent(type="text", text=result)]
    elif name == "add_routing_rule":
        result = await add_routing_rule(
            client,
            arguments.get("src_address"),
            arguments.get("dst_address"),
            arguments.get("routing_mark"),
            arguments.get("table", "main"),
            arguments.get("action", "lookup"),
            arguments.get("comment")
        )
        return [TextContent(type="text", text=result)]
    elif name == "delete_routing_rule":
        result = await delete_routing_rule(client, arguments["rule_id"])
        return [TextContent(type="text", text=result)]
    elif name == "toggle_routing_rule":
        result = await toggle_routing_rule(client, arguments["rule_id"], arguments.get("enable", True))
        return [TextContent(type="text", text=result)]
    else:
        return [TextContent(type="text", text=f"❌ Unknown tool: {name}")]
