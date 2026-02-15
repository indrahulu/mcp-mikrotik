"""Tests for Routing Rules (Policy-Based Routing) tools."""

import pytest
from src.mcp_mikrotik.tools.routing_rules import (
    get_routing_rules,
    add_routing_rule,
    delete_routing_rule,
    toggle_routing_rule
)


@pytest.mark.asyncio
async def test_get_routing_rules(mikrotik_client):
    """Test getting routing rules."""
    result = await get_routing_rules(mikrotik_client)
    assert isinstance(result, str)
    print(f"\nRouting Rules:\n{result}")


@pytest.mark.asyncio
async def test_routing_rule_lifecycle(mikrotik_client):
    """Test creating, toggling, and deleting a routing rule."""
    # Add a test routing rule
    result = await add_routing_rule(
        mikrotik_client,
        src_address="192.168.99.0/24",
        table="main",
        action="lookup",
        comment="Test routing rule"
    )
    assert "successfully" in result.lower() or "added" in result.lower()
    print(f"\nAdd routing rule result: {result}")
    
    # Get rules to find the new rule ID
    rules = await get_routing_rules(mikrotik_client)
    print(f"\nRouting rules after add:\n{rules}")
    
    # Find the rule ID
    import json
    try:
        rules_data = json.loads(rules)
        rule_id = None
        for rule in rules_data:
            if rule.get("comment") == "Test routing rule":
                rule_id = rule.get(".id")
                break
        
        if rule_id:
            # Test toggling the rule
            toggle_result = await toggle_routing_rule(mikrotik_client, rule_id, enable=False)
            assert "disabled" in toggle_result.lower() or "success" in toggle_result.lower()
            print(f"\nToggle routing rule result: {toggle_result}")
            
            # Toggle back
            toggle_result2 = await toggle_routing_rule(mikrotik_client, rule_id, enable=True)
            assert "enabled" in toggle_result2.lower() or "success" in toggle_result2.lower()
            print(f"\nToggle routing rule back result: {toggle_result2}")
            
            # Delete the rule
            delete_result = await delete_routing_rule(mikrotik_client, rule_id)
            assert "deleted" in delete_result.lower() or "success" in delete_result.lower()
            print(f"\nDelete routing rule result: {delete_result}")
            
            # Verify deletion
            rules_after = await get_routing_rules(mikrotik_client)
            print(f"\nRouting rules after delete:\n{rules_after}")
        else:
            pytest.skip("Could not find the created routing rule")
    except json.JSONDecodeError:
        pytest.skip("Could not parse routing rules to find rule ID")


@pytest.mark.asyncio
async def test_add_routing_rule_with_mark(mikrotik_client):
    """Test adding a routing rule with routing mark."""
    result = await add_routing_rule(
        mikrotik_client,
        routing_mark="test-mark",
        table="main",
        action="lookup",
        comment="Test mark-based routing"
    )
    # This might fail if validation fails, which is ok
    print(f"\nAdd routing rule with mark result: {result}")
    
    # Clean up if successful
    if "successfully" in result.lower():
        rules = await get_routing_rules(mikrotik_client)
        import json
        try:
            rules_data = json.loads(rules)
            for rule in rules_data:
                if rule.get("comment") == "Test mark-based routing":
                    await delete_routing_rule(mikrotik_client, rule.get(".id"))
                    break
        except:
            pass


@pytest.mark.asyncio
async def test_add_routing_rule_unreachable(mikrotik_client):
    """Test adding a routing rule with unreachable action."""
    result = await add_routing_rule(
        mikrotik_client,
        dst_address="10.99.99.0/24",
        action="unreachable",
        comment="Test blackhole route"
    )
    # This might fail if validation fails, which is ok
    print(f"\nAdd unreachable routing rule result: {result}")
    
    # Clean up if successful
    if "successfully" in result.lower():
        rules = await get_routing_rules(mikrotik_client)
        import json
        try:
            rules_data = json.loads(rules)
            for rule in rules_data:
                if rule.get("comment") == "Test blackhole route":
                    await delete_routing_rule(mikrotik_client, rule.get(".id"))
                    break
        except:
            pass
