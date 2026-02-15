"""Firewall NAT management tools for Mikrotik RouterOS."""

from typing import Optional
from mcp.types import Tool, TextContent
from ..mikrotik_client import MikrotikClient

# Tool definitions
FIREWALL_NAT_TOOLS = [
    Tool(
        name="get_nat_rules",
        description="Get NAT rules from firewall. Can filter by chain (srcnat/dstnat).",
        inputSchema={
            "type": "object",
            "properties": {
                "chain": {
                    "type": "string",
                    "description": "Optional filter by chain (srcnat/dstnat)",
                    "enum": ["srcnat", "dstnat"]
                }
            }
        }
    ),
    Tool(
        name="add_nat_rule",
        description="Add a new NAT rule to firewall",
        inputSchema={
            "type": "object",
            "properties": {
                "chain": {"type": "string", "description": "Chain (srcnat/dstnat)"},
                "action": {"type": "string", "description": "Action (masquerade/dst-nat/src-nat/accept/drop)"},
                "src_address": {"type": "string", "description": "Source IP address or subnet"},
                "dst_address": {"type": "string", "description": "Destination IP address or subnet"},
                "protocol": {"type": "string", "description": "Protocol (tcp/udp/icmp)"},
                "dst_port": {"type": "string", "description": "Destination port"},
                "to_addresses": {"type": "string", "description": "NAT target address (for dst-nat/src-nat)"},
                "to_ports": {"type": "string", "description": "NAT target port (for dst-nat)"},
                "out_interface": {"type": "string", "description": "Output interface (for srcnat)"},
                "in_interface": {"type": "string", "description": "Input interface (for dstnat)"},
                "comment": {"type": "string", "description": "Rule comment"}
            },
            "required": ["chain", "action"]
        }
    ),
    Tool(
        name="delete_nat_rule",
        description="Delete a NAT rule by ID",
        inputSchema={
            "type": "object",
            "properties": {
                "rule_id": {"type": "string", "description": "NAT rule ID to delete (e.g., *A)"}
            },
            "required": ["rule_id"]
        }
    ),
    Tool(
        name="toggle_nat_rule",
        description="Enable or disable a NAT rule",
        inputSchema={
            "type": "object",
            "properties": {
                "rule_id": {"type": "string", "description": "NAT rule ID to toggle (e.g., *A)"},
                "enable": {"type": "boolean", "description": "True to enable, False to disable", "default": True}
            },
            "required": ["rule_id"]
        }
    )
]


async def get_nat_rules(client: MikrotikClient, chain: Optional[str] = None) -> str:
    """
    Get NAT rules from Mikrotik router.
    
    Args:
        client: Mikrotik client instance
        chain: Optional filter by chain (srcnat/dstnat)
        
    Returns:
        Formatted NAT rules information
    """
    try:
        # Get NAT rules
        endpoint = "/ip/firewall/nat"
        rules = await client.get(endpoint)
        
        # Filter by chain if specified
        if chain:
            rules = [r for r in rules if r.get("chain") == chain]
        
        if not rules:
            return f"No NAT rules found{f' for chain {chain}' if chain else ''}."
        
        # Format output
        output = [f"NAT Rules ({len(rules)} total):\n"]
        
        for rule in rules:
            rule_id = rule.get(".id", "N/A")
            chain_name = rule.get("chain", "N/A")
            action = rule.get("action", "N/A")
            protocol = rule.get("protocol", "any")
            src_addr = rule.get("src-address", "any")
            dst_addr = rule.get("dst-address", "any")
            dst_port = rule.get("dst-port", "any")
            to_addr = rule.get("to-addresses", "N/A")
            to_port = rule.get("to-ports", "N/A")
            out_iface = rule.get("out-interface", "any")
            in_iface = rule.get("in-interface", "any")
            disabled = rule.get("disabled", "false")
            comment = rule.get("comment", "")
            
            status = "DISABLED" if disabled in ["true", True] else "ACTIVE"
            
            output.append(f"ID: {rule_id} [{status}]")
            output.append(f"  Chain: {chain_name}")
            output.append(f"  Action: {action}")
            
            if action == "masquerade":
                output.append(f"  Out Interface: {out_iface}")
            elif action == "dst-nat":
                output.append(f"  To Addresses: {to_addr}")
                if to_port != "N/A":
                    output.append(f"  To Ports: {to_port}")
            elif action == "src-nat":
                output.append(f"  To Addresses: {to_addr}")
            
            output.append(f"  Protocol: {protocol}")
            output.append(f"  Src Address: {src_addr}")
            output.append(f"  Dst Address: {dst_addr}")
            if dst_port != "any":
                output.append(f"  Dst Port: {dst_port}")
            if in_iface != "any":
                output.append(f"  In Interface: {in_iface}")
            if comment:
                output.append(f"  Comment: {comment}")
            output.append("")
        
        return "\n".join(output)
        
    except Exception as e:
        return f"Error getting NAT rules: {str(e)}"


async def add_nat_rule(
    client: MikrotikClient,
    chain: str,
    action: str,
    src_address: Optional[str] = None,
    dst_address: Optional[str] = None,
    protocol: Optional[str] = None,
    dst_port: Optional[str] = None,
    to_addresses: Optional[str] = None,
    to_ports: Optional[str] = None,
    out_interface: Optional[str] = None,
    in_interface: Optional[str] = None,
    comment: Optional[str] = None
) -> str:
    """
    Add a new NAT rule.
    
    Args:
        client: Mikrotik client instance
        chain: Chain (srcnat/dstnat)
        action: Action (masquerade/dst-nat/src-nat/accept/drop)
        src_address: Source IP address or subnet
        dst_address: Destination IP address or subnet
        protocol: Protocol (tcp/udp/icmp)
        dst_port: Destination port
        to_addresses: NAT target address (for dst-nat/src-nat)
        to_ports: NAT target port (for dst-nat)
        out_interface: Output interface (for srcnat)
        in_interface: Input interface (for dstnat)
        comment: Rule comment
        
    Returns:
        Success message with rule ID
    """
    try:
        # Build rule data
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
        if dst_port:
            data["dst-port"] = dst_port
        if to_addresses:
            data["to-addresses"] = to_addresses
        if to_ports:
            data["to-ports"] = to_ports
        if out_interface:
            data["out-interface"] = out_interface
        if in_interface:
            data["in-interface"] = in_interface
        if comment:
            data["comment"] = comment
        
        # Add NAT rule
        result = await client.post("/ip/firewall/nat/add", data)
        rule_id = result.get("ret", "unknown")
        
        return f"NAT rule added successfully with ID: {rule_id}"
        
    except Exception as e:
        return f"Error adding NAT rule: {str(e)}"


async def delete_nat_rule(client: MikrotikClient, rule_id: str) -> str:
    """
    Delete a NAT rule by ID.
    
    Args:
        client: Mikrotik client instance
        rule_id: NAT rule ID to delete (e.g., "*A")
        
    Returns:
        Success or error message
    """
    try:
        await client.delete(f"/ip/firewall/nat/{rule_id}")
        return f"NAT rule {rule_id} deleted successfully."
    except Exception as e:
        return f"Error deleting NAT rule: {str(e)}"


async def toggle_nat_rule(client: MikrotikClient, rule_id: str, enable: bool = True) -> str:
    """
    Enable or disable a NAT rule.
    
    Args:
        client: Mikrotik client instance
        rule_id: NAT rule ID to toggle (e.g., "*A")
        enable: True to enable, False to disable
        
    Returns:
        Success or error message
    """
    try:
        data = {"disabled": "false" if enable else "true"}
        await client.patch(f"/ip/firewall/nat/{rule_id}", data)
        
        action = "enabled" if enable else "disabled"
        return f"NAT rule {rule_id} {action} successfully."
    except Exception as e:
        return f"Error toggling NAT rule: {str(e)}"


async def handle_firewall_nat_tool(name: str, arguments: dict, client: MikrotikClient) -> list[TextContent]:
    """Handle firewall NAT tool calls."""
    from mcp.types import TextContent
    
    if name == "get_nat_rules":
        result = await get_nat_rules(client, arguments.get("chain"))
        return [TextContent(type="text", text=result)]
    elif name == "add_nat_rule":
        result = await add_nat_rule(
            client,
            arguments["chain"],
            arguments["action"],
            arguments.get("src_address"),
            arguments.get("dst_address"),
            arguments.get("protocol"),
            arguments.get("dst_port"),
            arguments.get("to_addresses"),
            arguments.get("to_ports"),
            arguments.get("out_interface"),
            arguments.get("in_interface"),
            arguments.get("comment")
        )
        return [TextContent(type="text", text=result)]
    elif name == "delete_nat_rule":
        result = await delete_nat_rule(client, arguments["rule_id"])
        return [TextContent(type="text", text=result)]
    elif name == "toggle_nat_rule":
        result = await toggle_nat_rule(client, arguments["rule_id"], arguments.get("enable", True))
        return [TextContent(type="text", text=result)]
    else:
        return [TextContent(type="text", text=f"❌ Unknown tool: {name}")]

