"""Tests for Phase 2 routing management tools."""

import pytest


@pytest.mark.asyncio
async def test_add_static_route(mikrotik_client):
    """Test adding a static route."""
    test_route = {
        "dst-address": "10.99.99.0/24",
        "gateway": "192.168.1.1",
        "distance": "250",
        "comment": "MCP_TEST_ROUTE_DELETE_ME"
    }
    
    result = await mikrotik_client.post("ip/route/add", test_route)
    route_id = result.get('ret')
    
    assert route_id is not None
    assert route_id.startswith('*')
    
    print(f"✓ Created test route ID: {route_id}")
    print(f"   Destination: {test_route['dst-address']}")
    print(f"   Gateway: {test_route['gateway']}")
    
    # Cleanup
    await mikrotik_client.delete(f"ip/route/{route_id}")


@pytest.mark.asyncio
async def test_delete_route(mikrotik_client):
    """Test deleting a route."""
    # Create test route first
    test_route = {
        "dst-address": "10.88.88.0/24",
        "gateway": "192.168.1.1",
        "distance": "250",
        "comment": "MCP_TEST_DELETE_NOW"
    }
    
    result = await mikrotik_client.post("ip/route/add", test_route)
    route_id = result.get('ret')
    
    # Delete it
    await mikrotik_client.delete(f"ip/route/{route_id}")
    
    # Verify deletion
    routes = await mikrotik_client.get("ip/route")
    deleted = not any(r.get('.id') == route_id for r in routes)
    
    assert deleted
    print(f"✓ Route deleted successfully")
