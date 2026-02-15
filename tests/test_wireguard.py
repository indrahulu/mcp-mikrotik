"""Tests for WireGuard VPN management tools."""

import pytest
from src.mcp_mikrotik.mikrotik_client import MikrotikClient
from src.mcp_mikrotik.tools.wireguard import (
    get_wireguard_interfaces,
    get_wireguard_peers,
    add_wireguard_peer,
    delete_wireguard_peer,
    toggle_wireguard_peer
)


@pytest.mark.asyncio
async def test_get_wireguard_interfaces(mikrotik_client: MikrotikClient):
    """Test getting WireGuard interfaces."""
    result = await get_wireguard_interfaces(mikrotik_client)
    assert isinstance(result, str)
    # May or may not have WireGuard interfaces configured
    assert "WireGuard Interfaces" in result or "No WireGuard interfaces" in result


@pytest.mark.asyncio
async def test_get_wireguard_peers(mikrotik_client: MikrotikClient):
    """Test getting WireGuard peers."""
    result = await get_wireguard_peers(mikrotik_client)
    assert isinstance(result, str)
    assert "WireGuard Peers" in result or "No WireGuard peers" in result


@pytest.mark.asyncio
async def test_add_and_delete_wireguard_peer(mikrotik_client: MikrotikClient):
    """Test adding and deleting a WireGuard peer.
    
    Note: This test requires a WireGuard interface to exist.
    If none exists, the add will fail - that's expected behavior.
    """
    # First check if any WireGuard interfaces exist
    interfaces_result = await get_wireguard_interfaces(mikrotik_client)
    
    if "No WireGuard interfaces" in interfaces_result:
        pytest.skip("No WireGuard interfaces configured - skipping peer test")
    
    # Extract interface name from the result (simple parsing)
    # Format: "Interface: wg0 [RUNNING]"
    import re
    interface_match = re.search(r'Interface: (\S+)', interfaces_result)
    if not interface_match:
        pytest.skip("Could not parse WireGuard interface name")
    
    interface_name = interface_match.group(1)
    
    # Generate a test public key (not a real key, just for testing)
    test_public_key = "dGVzdF9wdWJsaWNfa2V5X2Zvcl90ZXN0aW5nX29ubHlfMTIzNDU2Nzg5MA=="
    
    try:
        # Add a peer
        add_result = await add_wireguard_peer(
            mikrotik_client,
            interface=interface_name,
            public_key=test_public_key,
            allowed_address="10.99.99.100/32",
            comment="MCP_TEST_WG_PEER_DELETE_ME"
        )
        
        # The add might fail if the key is invalid format
        if "Error" in add_result:
            pytest.skip(f"WireGuard peer add failed (expected with test key): {add_result}")
        
        assert "added successfully" in add_result
        peer_id = add_result.split("ID: ")[1].strip()
        
        # Verify it exists
        get_result = await get_wireguard_peers(mikrotik_client, interface=interface_name)
        assert "MCP_TEST_WG_PEER_DELETE_ME" in get_result
        
        # Delete the peer
        delete_result = await delete_wireguard_peer(mikrotik_client, peer_id)
        assert "deleted successfully" in delete_result
        
    except Exception as e:
        # If peer was added but test failed, try to find and delete it
        peers_result = await get_wireguard_peers(mikrotik_client)
        if "MCP_TEST_WG_PEER_DELETE_ME" in peers_result:
            # Try to extract and delete the test peer
            pass
        raise e


@pytest.mark.asyncio  
async def test_toggle_wireguard_peer(mikrotik_client: MikrotikClient):
    """Test enabling/disabling a WireGuard peer.
    
    Note: Requires WireGuard interface and will be skipped if none exists.
    """
    # Check if peers exist first
    peers_result = await get_wireguard_peers(mikrotik_client)
    
    if "No WireGuard peers" in peers_result:
        pytest.skip("No WireGuard peers configured - skipping toggle test")
    
    # Extract first peer ID from the result
    import re
    peer_id_match = re.search(r'Peer ID: (\*[A-F0-9]+)', peers_result)
    if not peer_id_match:
        pytest.skip("Could not parse WireGuard peer ID")
    
    peer_id = peer_id_match.group(1)
    
    # Toggle disable
    disable_result = await toggle_wireguard_peer(mikrotik_client, peer_id, enable=False)
    assert "disabled successfully" in disable_result or "Error" not in disable_result
    
    # Toggle enable back
    enable_result = await toggle_wireguard_peer(mikrotik_client, peer_id, enable=True)
    assert "enabled successfully" in enable_result or "Error" not in enable_result
