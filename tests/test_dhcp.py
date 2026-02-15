"""Tests for Phase 3 DHCP advanced management tools."""

import pytest


@pytest.mark.asyncio
async def test_get_dhcp_server(mikrotik_client):
    """Test getting DHCP server configuration."""
    servers = await mikrotik_client.get("ip/dhcp-server")
    
    assert isinstance(servers, list)
    
    print(f"✓ Found {len(servers)} DHCP server(s)")
    if servers:
        s = servers[0]
        print(f"   Name: {s.get('name')}")
        print(f"   Interface: {s.get('interface')}")


@pytest.mark.asyncio
async def test_add_dhcp_lease(mikrotik_client):
    """Test adding a static DHCP lease."""
    test_lease = {
        "address": "192.168.88.250",
        "mac-address": "00:00:00:00:00:FF",
        "comment": "MCP_TEST_DELETE_ME"
    }
    
    result = await mikrotik_client.post("ip/dhcp-server/lease/add", test_lease)
    lease_id = result.get('ret')
    
    assert lease_id is not None
    assert lease_id.startswith('*')
    
    print(f"✓ Created test lease ID: {lease_id}")
    print(f"   IP: {test_lease['address']}")
    print(f"   MAC: {test_lease['mac-address']}")
    
    # Cleanup
    await mikrotik_client.delete(f"ip/dhcp-server/lease/{lease_id}")


@pytest.mark.asyncio
async def test_remove_dhcp_lease(mikrotik_client):
    """Test removing a DHCP lease."""
    # Create test lease first
    test_lease = {
        "address": "192.168.88.251",
        "mac-address": "00:00:00:00:00:FE",
        "comment": "MCP_TEST_DELETE_NOW"
    }
    
    result = await mikrotik_client.post("ip/dhcp-server/lease/add", test_lease)
    lease_id = result.get('ret')
    
    # Delete it
    await mikrotik_client.delete(f"ip/dhcp-server/lease/{lease_id}")
    
    # Verify deletion
    leases = await mikrotik_client.get("ip/dhcp-server/lease")
    deleted = not any(l.get('.id') == lease_id for l in leases)
    
    assert deleted
    print(f"✓ Lease deleted successfully")
