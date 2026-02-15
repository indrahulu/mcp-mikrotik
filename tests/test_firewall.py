"""Tests for Phase 2 firewall management tools."""

import pytest


@pytest.mark.asyncio
async def test_add_firewall_rule(mikrotik_client):
    """Test adding a firewall rule."""
    test_rule = {
        "chain": "forward",
        "action": "accept",
        "protocol": "tcp",
        "dst-port": "9999",
        "comment": "MCP_TEST_DELETE_ME"
    }
    
    result = await mikrotik_client.post("ip/firewall/filter/add", test_rule)
    rule_id = result.get('ret')
    
    assert rule_id is not None
    assert rule_id.startswith('*')
    
    print(f"✓ Created test rule ID: {rule_id}")
    print(f"   Chain: {test_rule['chain']}, Action: {test_rule['action']}")
    print(f"   Port: {test_rule['dst-port']}")
    
    # Cleanup
    await mikrotik_client.delete(f"ip/firewall/filter/{rule_id}")
    return rule_id


@pytest.mark.asyncio
async def test_toggle_firewall_rule(mikrotik_client):
    """Test enabling/disabling a firewall rule."""
    # Create test rule first
    test_rule = {
        "chain": "forward",
        "action": "accept",
        "protocol": "tcp",
        "dst-port": "9998",
        "comment": "MCP_TEST_TOGGLE"
    }
    
    result = await mikrotik_client.post("ip/firewall/filter/add", test_rule)
    rule_id = result.get('ret')
    
    try:
        # Test disable
        await mikrotik_client.patch(f"ip/firewall/filter/{rule_id}", {"disabled": "true"})
        
        # Verify disabled
        rules = await mikrotik_client.get("ip/firewall/filter")
        test_rule_obj = next((r for r in rules if r.get('.id') == rule_id), None)
        assert test_rule_obj is not None
        assert test_rule_obj.get('disabled') in ['true', True]
        
        print(f"✓ Rule disabled successfully")
        
        # Test enable
        await mikrotik_client.patch(f"ip/firewall/filter/{rule_id}", {"disabled": "false"})
        
        # Verify enabled
        rules = await mikrotik_client.get("ip/firewall/filter")
        test_rule_obj = next((r for r in rules if r.get('.id') == rule_id), None)
        is_enabled = not test_rule_obj.get('disabled') or test_rule_obj.get('disabled') in ['false', False]
        assert is_enabled
        
        print(f"✓ Rule enabled successfully")
        
    finally:
        # Cleanup
        await mikrotik_client.delete(f"ip/firewall/filter/{rule_id}")


@pytest.mark.asyncio
async def test_delete_firewall_rule(mikrotik_client):
    """Test deleting a firewall rule."""
    # Create test rule first
    test_rule = {
        "chain": "forward",
        "action": "drop",
        "comment": "MCP_TEST_DELETE_IMMEDIATELY"
    }
    
    result = await mikrotik_client.post("ip/firewall/filter/add", test_rule)
    rule_id = result.get('ret')
    
    # Delete it
    await mikrotik_client.delete(f"ip/firewall/filter/{rule_id}")
    
    # Verify deletion
    rules = await mikrotik_client.get("ip/firewall/filter")
    deleted = not any(r.get('.id') == rule_id for r in rules)
    
    assert deleted
    print(f"✓ Rule deleted successfully")
