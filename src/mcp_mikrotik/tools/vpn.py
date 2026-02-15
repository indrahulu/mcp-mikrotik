"""VPN management tools for Mikrotik RouterOS."""

from typing import Any
from mcp.types import Tool, TextContent


# Tool definitions
VPN_TOOLS = [
    Tool(
        name="get_ppp_active",
        description="Get active PPP connections (VPN, PPPoE, PPTP, L2TP)",
        inputSchema={
            "type": "object",
            "properties": {},
            "required": []
        }
    ),
    Tool(
        name="get_ppp_secrets",
        description="Get PPP secrets (VPN user accounts)",
        inputSchema={
            "type": "object",
            "properties": {},
            "required": []
        }
    ),
    Tool(
        name="disconnect_ppp",
        description="Disconnect an active PPP session",
        inputSchema={
            "type": "object",
            "properties": {
                "session_id": {
                    "type": "string",
                    "description": "The .id of the active session to disconnect"
                }
            },
            "required": ["session_id"]
        }
    ),
]


def format_ppp_active(sessions: list) -> str:
    """Format active PPP sessions."""
    lines = ["🔐 **Active PPP Sessions**\n"]
    
    if not sessions:
        lines.append("No active PPP sessions")
        return "\n".join(lines)
    
    for session in sessions:
        name = session.get('name', 'N/A')
        service = session.get('service', 'N/A')
        caller_id = session.get('caller-id', 'N/A')
        address = session.get('address', 'N/A')
        uptime = session.get('uptime', 'N/A')
        
        lines.append(f"🟢 **{name}**")
        lines.append(f"   Service: {service}")
        lines.append(f"   Caller ID: {caller_id}")
        lines.append(f"   Address: {address}")
        lines.append(f"   Uptime: {uptime}")
        
        # Show encoding if available
        if session.get('encoding'):
            lines.append(f"   Encoding: {session.get('encoding')}")
        
        lines.append("")
    
    return "\n".join(lines)


def format_ppp_secrets(secrets: list) -> str:
    """Format PPP secrets."""
    lines = ["🔑 **PPP Secrets (VPN Users)**\n"]
    
    if not secrets:
        lines.append("No PPP secrets configured")
        return "\n".join(lines)
    
    for secret in secrets:
        name = secret.get('name', 'N/A')
        service = secret.get('service', 'any')
        local_address = secret.get('local-address', 'N/A')
        remote_address = secret.get('remote-address', 'N/A')
        disabled = secret.get('disabled', False)
        
        status = "🔴" if disabled else "🟢"
        lines.append(f"{status} **{name}**")
        lines.append(f"   Service: {service}")
        lines.append(f"   Local Address: {local_address}")
        lines.append(f"   Remote Address: {remote_address}")
        
        if secret.get('profile'):
            lines.append(f"   Profile: {secret.get('profile')}")
        if secret.get('comment'):
            lines.append(f"   💬 {secret.get('comment')}")
        
        lines.append("")
    
    return "\n".join(lines)


async def handle_vpn_tool(name: str, arguments: Any, client) -> list[TextContent]:
    """Handle VPN management tool calls."""
    
    if name == "get_ppp_active":
        result = await client.get("ppp/active")
        return [TextContent(
            type="text",
            text=format_ppp_active(result)
        )]
    
    elif name == "get_ppp_secrets":
        result = await client.get("ppp/secret")
        return [TextContent(
            type="text",
            text=format_ppp_secrets(result)
        )]
    
    elif name == "disconnect_ppp":
        session_id = arguments["session_id"]
        await client.delete(f"ppp/active/{session_id}")
        return [TextContent(
            type="text",
            text=f"✅ PPP session {session_id} disconnected successfully!"
        )]
    
    else:
        return [TextContent(
            type="text",
            text=f"❌ Unknown VPN tool: {name}"
        )]
