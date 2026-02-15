"""WireGuard VPN management tools for Mikrotik RouterOS."""

from typing import Optional
from mcp.types import Tool, TextContent
from ..mikrotik_client import MikrotikClient

# Tool definitions
WIREGUARD_TOOLS = [
    Tool(
        name="get_wireguard_interfaces",
        description="Get WireGuard interface configuration",
        inputSchema={"type": "object", "properties": {}}
    ),
    Tool(
        name="get_wireguard_peers",
        description="Get WireGuard peer configuration. Can filter by interface.",
        inputSchema={
            "type": "object",
            "properties": {
                "interface": {"type": "string", "description": "Optional filter by interface name"}
            }
        }
    ),
    Tool(
        name="add_wireguard_peer",
        description="Add a new WireGuard peer",
        inputSchema={
            "type": "object",
            "properties": {
                "interface": {"type": "string", "description": "WireGuard interface name"},
                "public_key": {"type": "string", "description": "Peer's public key"},
                "allowed_address": {"type": "string", "description": "Allowed IP address/subnet for peer"},
                "endpoint_address": {"type": "string", "description": "Optional peer endpoint address"},
                "endpoint_port": {"type": "string", "description": "Optional peer endpoint port"},
                "preshared_key": {"type": "string", "description": "Optional preshared key"},
                "comment": {"type": "string", "description": "Optional comment"}
            },
            "required": ["interface", "public_key", "allowed_address"]
        }
    ),
    Tool(
        name="delete_wireguard_peer",
        description="Delete a WireGuard peer by ID",
        inputSchema={
            "type": "object",
            "properties": {
                "peer_id": {"type": "string", "description": "Peer ID to delete (e.g., *A)"}
            },
            "required": ["peer_id"]
        }
    ),
    Tool(
        name="toggle_wireguard_peer",
        description="Enable or disable a WireGuard peer",
        inputSchema={
            "type": "object",
            "properties": {
                "peer_id": {"type": "string", "description": "Peer ID to toggle (e.g., *A)"},
                "enable": {"type": "boolean", "description": "True to enable, False to disable", "default": True}
            },
            "required": ["peer_id"]
        }
    )
]


async def get_wireguard_interfaces(client: MikrotikClient) -> str:
    """
    Get WireGuard interface configuration.
    
    Args:
        client: Mikrotik client instance
        
    Returns:
        Formatted WireGuard interface information
    """
    try:
        interfaces = await client.get("/interface/wireguard")
        
        if not interfaces:
            return "No WireGuard interfaces configured."
        
        output = [f"WireGuard Interfaces ({len(interfaces)}):\n"]
        
        for iface in interfaces:
            name = iface.get("name", "N/A")
            listen_port = iface.get("listen-port", "N/A")
            mtu = iface.get("mtu", "N/A")
            disabled = iface.get("disabled", "false")
            running = iface.get("running", "false")
            public_key = iface.get("public-key", "N/A")
            
            status = "DISABLED" if disabled in ["true", True] else ("RUNNING" if running in ["true", True] else "STOPPED")
            
            output.append(f"Interface: {name} [{status}]")
            output.append(f"  Listen Port: {listen_port}")
            output.append(f"  MTU: {mtu}")
            output.append(f"  Public Key: {public_key}")
            output.append("")
        
        return "\n".join(output)
        
    except Exception as e:
        return f"Error getting WireGuard interfaces: {str(e)}"


async def get_wireguard_peers(client: MikrotikClient, interface: Optional[str] = None) -> str:
    """
    Get WireGuard peer configuration.
    
    Args:
        client: Mikrotik client instance
        interface: Optional filter by interface name
        
    Returns:
        Formatted WireGuard peer information
    """
    try:
        peers = await client.get("/interface/wireguard/peers")
        
        if interface:
            peers = [p for p in peers if p.get("interface") == interface]
        
        if not peers:
            return f"No WireGuard peers found{f' for interface {interface}' if interface else ''}."
        
        output = [f"WireGuard Peers ({len(peers)}):\n"]
        
        for peer in peers:
            peer_id = peer.get(".id", "N/A")
            iface = peer.get("interface", "N/A")
            public_key = peer.get("public-key", "N/A")
            allowed_address = peer.get("allowed-address", "N/A")
            endpoint = peer.get("endpoint-address", "N/A")
            endpoint_port = peer.get("endpoint-port", "N/A")
            current_endpoint = peer.get("current-endpoint-address", "none")
            current_port = peer.get("current-endpoint-port", "")
            last_handshake = peer.get("last-handshake", "never")
            rx = peer.get("rx", "0")
            tx = peer.get("tx", "0")
            disabled = peer.get("disabled", "false")
            comment = peer.get("comment", "")
            
            status = "DISABLED" if disabled in ["true", True] else "ACTIVE"
            
            output.append(f"Peer ID: {peer_id} [{status}]")
            output.append(f"  Interface: {iface}")
            output.append(f"  Public Key: {public_key}")
            output.append(f"  Allowed Address: {allowed_address}")
            if endpoint != "N/A":
                output.append(f"  Endpoint: {endpoint}:{endpoint_port}")
            if current_endpoint != "none":
                output.append(f"  Current Endpoint: {current_endpoint}:{current_port}")
            output.append(f"  Last Handshake: {last_handshake}")
            output.append(f"  RX: {rx} bytes, TX: {tx} bytes")
            if comment:
                output.append(f"  Comment: {comment}")
            output.append("")
        
        return "\n".join(output)
        
    except Exception as e:
        return f"Error getting WireGuard peers: {str(e)}"


async def add_wireguard_peer(
    client: MikrotikClient,
    interface: str,
    public_key: str,
    allowed_address: str,
    endpoint_address: Optional[str] = None,
    endpoint_port: Optional[str] = None,
    preshared_key: Optional[str] = None,
    comment: Optional[str] = None
) -> str:
    """
    Add a new WireGuard peer.
    
    Args:
        client: Mikrotik client instance
        interface: WireGuard interface name
        public_key: Peer's public key
        allowed_address: Allowed IP address/subnet for peer
        endpoint_address: Optional peer endpoint address
        endpoint_port: Optional peer endpoint port
        preshared_key: Optional preshared key for additional security
        comment: Optional comment
        
    Returns:
        Success message with peer ID
    """
    try:
        data = {
            "interface": interface,
            "public-key": public_key,
            "allowed-address": allowed_address
        }
        
        if endpoint_address:
            data["endpoint-address"] = endpoint_address
        if endpoint_port:
            data["endpoint-port"] = endpoint_port
        if preshared_key:
            data["preshared-key"] = preshared_key
        if comment:
            data["comment"] = comment
        
        result = await client.post("/interface/wireguard/peers/add", data)
        peer_id = result.get("ret", "unknown")
        
        return f"WireGuard peer added successfully with ID: {peer_id}"
        
    except Exception as e:
        return f"Error adding WireGuard peer: {str(e)}"


async def delete_wireguard_peer(client: MikrotikClient, peer_id: str) -> str:
    """
    Delete a WireGuard peer by ID.
    
    Args:
        client: Mikrotik client instance
        peer_id: Peer ID to delete (e.g., "*A")
        
    Returns:
        Success or error message
    """
    try:
        await client.delete(f"/interface/wireguard/peers/{peer_id}")
        return f"WireGuard peer {peer_id} deleted successfully."
    except Exception as e:
        return f"Error deleting WireGuard peer: {str(e)}"


async def toggle_wireguard_peer(client: MikrotikClient, peer_id: str, enable: bool = True) -> str:
    """
    Enable or disable a WireGuard peer.
    
    Args:
        client: Mikrotik client instance
        peer_id: Peer ID to toggle (e.g., "*A")
        enable: True to enable, False to disable
        
    Returns:
        Success or error message
    """
    try:
        data = {"disabled": "false" if enable else "true"}
        await client.patch(f"/interface/wireguard/peers/{peer_id}", data)
        
        action = "enabled" if enable else "disabled"
        return f"WireGuard peer {peer_id} {action} successfully."
    except Exception as e:
        return f"Error toggling WireGuard peer: {str(e)}"


async def handle_wireguard_tool(name: str, arguments: dict, client: MikrotikClient) -> list[TextContent]:
    """Handle WireGuard tool calls."""
    from mcp.types import TextContent
    
    if name == "get_wireguard_interfaces":
        result = await get_wireguard_interfaces(client)
        return [TextContent(type="text", text=result)]
    elif name == "get_wireguard_peers":
        result = await get_wireguard_peers(client, arguments.get("interface"))
        return [TextContent(type="text", text=result)]
    elif name == "add_wireguard_peer":
        result = await add_wireguard_peer(
            client,
            arguments["interface"],
            arguments["public_key"],
            arguments["allowed_address"],
            arguments.get("endpoint_address"),
            arguments.get("endpoint_port"),
            arguments.get("preshared_key"),
            arguments.get("comment")
        )
        return [TextContent(type="text", text=result)]
    elif name == "delete_wireguard_peer":
        result = await delete_wireguard_peer(client, arguments["peer_id"])
        return [TextContent(type="text", text=result)]
    elif name == "toggle_wireguard_peer":
        result = await toggle_wireguard_peer(client, arguments["peer_id"], arguments.get("enable", True))
        return [TextContent(type="text", text=result)]
    else:
        return [TextContent(type="text", text=f"❌ Unknown tool: {name}")]
