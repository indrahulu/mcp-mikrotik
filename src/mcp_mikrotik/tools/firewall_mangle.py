"""Firewall Mangle management tools for Mikrotik RouterOS."""

from typing import Optional
from mcp.types import Tool, TextContent
from ..mikrotik_client import MikrotikClient

# Tool definitions
FIREWALL_MANGLE_TOOLS = [
    Tool(
        name="get_mangle_rules",
        description="Get mangle rules from firewall. Can filter by chain.",
        inputSchema={
            "type": "object",
            "properties": {
                "chain": {"type": "string", "description": "Optional filter by chain (prerouting/postrouting/input/output/forward)"}
            }
        }
    ),
    Tool(
        name="add_mangle_rule",
        description="Add a new mangle rule for packet/connection marking",
        inputSchema={
            "type": "object",
            "properties": {
                "chain": {"type": "string", "description": "Chain (prerouting/postrouting/input/output/forward)"},
                "action": {"type": "string", "description": "Action (mark-packet/mark-connection/mark-routing/change-ttl)"},
                "src_address": {"type": "string", "description": "Source IP address or subnet"},
                "dst_address": {"type": "string", "description": "Destination IP address or subnet"},
                "protocol": {"type": "string", "description": "Protocol (tcp/udp/icmp)"},
                "in_interface": {"type": "string", "description": "Input interface"},
                "out_interface": {"type": "string", "description": "Output interface"},
                "new_packet_mark": {"type": "string", "description": "New packet mark name"},
                "new_connection_mark": {"type": "string", "description": "New connection mark name"},
                "new_routing_mark": {"type": "string", "description": "New routing mark name"},
                "passthrough": {"type": "boolean", "description": "Continue processing rules", "default": True},
                "comment": {"type": "string", "description": "Rule comment"}
            },
            "required": ["chain", "action"]
        }
    ),
    Tool(
        name="delete_mangle_rule",
        description="Delete a mangle rule by ID",
        inputSchema={
            "type": "object",
            "properties": {
                "rule_id": {"type": "string", "description": "Mangle rule ID to delete (e.g., *A)"}
            },
            "required": ["rule_id"]
        }
    ),
    Tool(
        name="toggle_mangle_rule",
        description="Enable or disable a mangle rule",
        inputSchema={
            "type": "object",
            "properties": {
                "rule_id": {"type": "string", "description": "Mangle rule ID to toggle (e.g., *A)"},
                "enable": {"type": "boolean", "description": "True to enable, False to disable", "default": True}
            },
            "required": ["rule_id"]
        }
    )
]


async def get_mangle_rules(client: MikrotikClient, chain: Optional[str] = None) -> str:
    """
    Get mangle rules from Mikrotik router.
    
    Args:
        client: Mikrotik client instance
        chain: Optional filter by chain (prerouting/postrouting/input/output/forward)
        
    Returns:
        Formatted mangle rules information
    """
    try:
        rules = await client.get("/ip/firewall/mangle")
        
        if chain:
            rules = [r for r in rules if r.get("chain") == chain]
        
        if not rules:
            return f"No mangle rules found{f' for chain {chain}' if chain else ''}."
        
        output = [f"Mangle Rules ({len(rules)} total):\n"]
        
        for rule in rules:
            rule_id = rule.get(".id", "N/A")
            chain_name = rule.get("chain", "N/A")
            action = rule.get("action", "N/A")
            protocol = rule.get("protocol", "any")
            src_addr = rule.get("src-address", "any")
            dst_addr = rule.get("dst-address", "any")
            in_iface = rule.get("in-interface", "any")
            out_iface = rule.get("out-interface", "any")
            disabled = rule.get("disabled", "false")
            comment = rule.get("comment", "")
            
            # Action-specific fields
            new_packet_mark = rule.get("new-packet-mark", "")
            new_connection_mark = rule.get("new-connection-mark", "")
            new_routing_mark = rule.get("new-routing-mark", "")
            passthrough = rule.get("passthrough", "")
            
            status = "DISABLED" if disabled in ["true", True] else "ACTIVE"
            
            output.append(f"ID: {rule_id} [{status}]")
            output.append(f"  Chain: {chain_name}")
            output.append(f"  Action: {action}")
            
            if new_packet_mark:
                output.append(f"  New Packet Mark: {new_packet_mark}")
            if new_connection_mark:
                output.append(f"  New Connection Mark: {new_connection_mark}")
            if new_routing_mark:
                output.append(f"  New Routing Mark: {new_routing_mark}")
            if passthrough:
                output.append(f"  Passthrough: {passthrough}")
            
            output.append(f"  Protocol: {protocol}")
            output.append(f"  Src Address: {src_addr}")
            output.append(f"  Dst Address: {dst_addr}")
            if in_iface != "any":
                output.append(f"  In Interface: {in_iface}")
            if out_iface != "any":
                output.append(f"  Out Interface: {out_iface}")
            if comment:
                output.append(f"  Comment: {comment}")
            output.append("")
        
        return "\n".join(output)
        
    except Exception as e:
        return f"Error getting mangle rules: {str(e)}"


async def add_mangle_rule(
    client: MikrotikClient,
    chain: str,
    action: str,
    src_address: Optional[str] = None,
    dst_address: Optional[str] = None,
    protocol: Optional[str] = None,
    in_interface: Optional[str] = None,
    out_interface: Optional[str] = None,
    new_packet_mark: Optional[str] = None,
    new_connection_mark: Optional[str] = None,
    new_routing_mark: Optional[str] = None,
    passthrough: bool = True,
    comment: Optional[str] = None
) -> str:
    """
    Add a new mangle rule.
    
    Args:
        client: Mikrotik client instance
        chain: Chain (prerouting/postrouting/input/output/forward)
        action: Action (mark-packet/mark-connection/mark-routing/change-ttl/etc)
        src_address: Source IP address or subnet
        dst_address: Destination IP address or subnet
        protocol: Protocol (tcp/udp/icmp)
        in_interface: Input interface
        out_interface: Output interface
        new_packet_mark: New packet mark name
        new_connection_mark: New connection mark name
        new_routing_mark: New routing mark name
        passthrough: Whether to continue processing rules
        comment: Rule comment
        
    Returns:
        Success message with rule ID
    """
    try:
        data = {
            "chain": chain,
            "action": action,
            "passthrough": "yes" if passthrough else "no"
        }
        
        if src_address:
            data["src-address"] = src_address
        if dst_address:
            data["dst-address"] = dst_address
        if protocol:
            data["protocol"] = protocol
        if in_interface:
            data["in-interface"] = in_interface
        if out_interface:
            data["out-interface"] = out_interface
        if new_packet_mark:
            data["new-packet-mark"] = new_packet_mark
        if new_connection_mark:
            data["new-connection-mark"] = new_connection_mark
        if new_routing_mark:
            data["new-routing-mark"] = new_routing_mark
        if comment:
            data["comment"] = comment
        
        result = await client.post("/ip/firewall/mangle/add", data)
        rule_id = result.get("ret", "unknown")
        
        return f"Mangle rule added successfully with ID: {rule_id}"
        
    except Exception as e:
        return f"Error adding mangle rule: {str(e)}"


async def delete_mangle_rule(client: MikrotikClient, rule_id: str) -> str:
    """
    Delete a mangle rule by ID.
    
    Args:
        client: Mikrotik client instance
        rule_id: Mangle rule ID to delete (e.g., "*A")
        
    Returns:
        Success or error message
    """
    try:
        await client.delete(f"/ip/firewall/mangle/{rule_id}")
        return f"Mangle rule {rule_id} deleted successfully."
    except Exception as e:
        return f"Error deleting mangle rule: {str(e)}"


async def toggle_mangle_rule(client: MikrotikClient, rule_id: str, enable: bool = True) -> str:
    """
    Enable or disable a mangle rule.
    
    Args:
        client: Mikrotik client instance
        rule_id: Mangle rule ID to toggle (e.g., "*A")
        enable: True to enable, False to disable
        
    Returns:
        Success or error message
    """
    try:
        data = {"disabled": "false" if enable else "true"}
        await client.patch(f"/ip/firewall/mangle/{rule_id}", data)
        
        action = "enabled" if enable else "disabled"
        return f"Mangle rule {rule_id} {action} successfully."
    except Exception as e:
        return f"Error toggling mangle rule: {str(e)}"


async def handle_firewall_mangle_tool(name: str, arguments: dict, client: MikrotikClient) -> list[TextContent]:
    """Handle firewall mangle tool calls."""
    from mcp.types import TextContent
    
    if name == "get_mangle_rules":
        result = await get_mangle_rules(client, arguments.get("chain"))
        return [TextContent(type="text", text=result)]
    elif name == "add_mangle_rule":
        result = await add_mangle_rule(
            client,
            arguments["chain"],
            arguments["action"],
            arguments.get("src_address"),
            arguments.get("dst_address"),
            arguments.get("protocol"),
            arguments.get("in_interface"),
            arguments.get("out_interface"),
            arguments.get("new_packet_mark"),
            arguments.get("new_connection_mark"),
            arguments.get("new_routing_mark"),
            arguments.get("passthrough", True),
            arguments.get("comment")
        )
        return [TextContent(type="text", text=result)]
    elif name == "delete_mangle_rule":
        result = await delete_mangle_rule(client, arguments["rule_id"])
        return [TextContent(type="text", text=result)]
    elif name == "toggle_mangle_rule":
        result = await toggle_mangle_rule(client, arguments["rule_id"], arguments.get("enable", True))
        return [TextContent(type="text", text=result)]
    else:
        return [TextContent(type="text", text=f"❌ Unknown tool: {name}")]
