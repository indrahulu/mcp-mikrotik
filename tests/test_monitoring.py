"""Tests for Phase 1 monitoring tools (read-only operations)."""

import pytest


@pytest.mark.asyncio
async def test_get_system_resources(mikrotik_client):
    """Test system resource monitoring."""
    result = await mikrotik_client.get("system/resource")
    
    assert result is not None
    assert "board-name" in result
    assert "version" in result
    assert "uptime" in result
    print(f"✓ Board: {result.get('board-name')}")
    print(f"✓ Version: {result.get('version')}")
    print(f"✓ Uptime: {result.get('uptime')}")


@pytest.mark.asyncio
async def test_get_interfaces(mikrotik_client):
    """Test network interfaces listing."""
    interfaces = await mikrotik_client.get("interface")
    
    assert isinstance(interfaces, list)
    assert len(interfaces) > 0
    
    # Check first interface has expected fields
    first_if = interfaces[0]
    assert "name" in first_if
    assert "type" in first_if
    
    print(f"✓ Found {len(interfaces)} interfaces")
    for iface in interfaces[:3]:
        status = "running" if iface.get("running") else "disabled"
        print(f"   - {iface.get('name')}: {iface.get('type')} ({status})")


@pytest.mark.asyncio
async def test_get_ip_addresses(mikrotik_client):
    """Test IP address configuration."""
    addresses = await mikrotik_client.get("ip/address")
    
    assert isinstance(addresses, list)
    assert len(addresses) > 0
    
    # Check first address has expected fields
    first_addr = addresses[0]
    assert "address" in first_addr
    assert "interface" in first_addr
    
    print(f"✓ Found {len(addresses)} IP addresses")
    for addr in addresses[:3]:
        print(f"   - {addr.get('address')} on {addr.get('interface')}")


@pytest.mark.asyncio
async def test_get_routes(mikrotik_client):
    """Test routing table."""
    routes = await mikrotik_client.get("ip/route")
    
    assert isinstance(routes, list)
    assert len(routes) > 0
    
    # Check first route has expected fields
    first_route = routes[0]
    assert "dst-address" in first_route or "gateway" in first_route
    
    print(f"✓ Found {len(routes)} routes")
    for route in routes[:3]:
        dst = route.get("dst-address", "default")
        gw = route.get("gateway", "N/A")
        print(f"   - {dst} via {gw}")


@pytest.mark.asyncio
async def test_get_dhcp_leases(mikrotik_client):
    """Test DHCP leases."""
    leases = await mikrotik_client.get("ip/dhcp-server/lease")
    
    assert isinstance(leases, list)
    
    print(f"✓ Found {len(leases)} DHCP leases")
    if leases:
        for lease in leases[:3]:
            addr = lease.get("address", "N/A")
            hostname = lease.get("host-name", "unknown")
            status = lease.get("status", "N/A")
            print(f"   - {addr}: {hostname} ({status})")


@pytest.mark.asyncio
async def test_get_firewall_rules(mikrotik_client):
    """Test firewall rules listing."""
    rules = await mikrotik_client.get("ip/firewall/filter")
    
    assert isinstance(rules, list)
    
    print(f"✓ Found {len(rules)} firewall rules")
    if rules:
        for rule in rules[:3]:
            chain = rule.get("chain", "N/A")
            action = rule.get("action", "N/A")
            print(f"   - Chain: {chain}, Action: {action}")


@pytest.mark.asyncio
async def test_get_logs(mikrotik_client):
    """Test system logs."""
    logs = await mikrotik_client.get("log")
    
    assert isinstance(logs, list)
    
    print(f"✓ Found {len(logs)} log entries")
    if logs:
        print(f"   (showing {min(5, len(logs))})")
        for log in logs[:5]:
            time = log.get("time", "N/A")
            topics = log.get("topics", "N/A")
            print(f"   - [{time}] {topics}")
