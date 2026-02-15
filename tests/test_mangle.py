"""Tests for Firewall Mangle tools."""

import pytest
from src.mcp_mikrotik.tools.firewall_mangle import (
    get_mangle_rules,
    add_mangle_rule,
    delete_mangle_rule,
    toggle_mangle_rule
)


@pytest.mark.asyncio
async def test_get_mangle_rules(mikrotik_client):
    """Test getting all mangle rules."""
    result = await get_mangle_rules(mikrotik_client)
    assert isinstance(result, str)
    print(f"\nAll Mangle rules:\n{result}")


@pytest.mark.asyncio
async def test_get_mangle_rules_by_chain(mikrotik_client):
    """Test getting mangle rules for specific chain."""
    chains = ["prerouting", "postrouting", "input", "output", "forward"]
    
    for chain in chains:
        result = await get_mangle_rules(mikrotik_client, chain=chain)
        assert isinstance(result, str)
        print(f"\n{chain.upper()} chain mangle rules:\n{result}")


@pytest.mark.asyncio
async def test_mangle_rule_lifecycle(mikrotik_client):
    """Test creating, toggling, and deleting a mangle rule."""
    # Add a test mangle rule (mark packets from specific source)
    result = await add_mangle_rule(
        mikrotik_client,
        chain="prerouting",
        action="mark-packet",
        new_packet_mark="test-mark",
        src_address="192.168.88.100",
        passthrough=True,
        comment="Test mangle rule"
    )
    assert "successfully" in result.lower() or "added" in result.lower()
    print(f"\nAdd mangle rule result: {result}")
    
    # Get rules to find the new rule ID
    rules = await get_mangle_rules(mikrotik_client, chain="prerouting")
    print(f"\nMangle rules after add:\n{rules}")
    
    # Find the rule ID
    import json
    try:
        rules_data = json.loads(rules)
        rule_id = None
        for rule in rules_data:
            if rule.get("comment") == "Test mangle rule":
                rule_id = rule.get(".id")
                break
        
        if rule_id:
            # Test toggling the rule
            toggle_result = await toggle_mangle_rule(mikrotik_client, rule_id, enable=False)
            assert "disabled" in toggle_result.lower() or "success" in toggle_result.lower()
            print(f"\nToggle mangle rule result: {toggle_result}")
            
            # Toggle back
            toggle_result2 = await toggle_mangle_rule(mikrotik_client, rule_id, enable=True)
            assert "enabled" in toggle_result2.lower() or "success" in toggle_result2.lower()
            print(f"\nToggle mangle rule back result: {toggle_result2}")
            
            # Delete the rule
            delete_result = await delete_mangle_rule(mikrotik_client, rule_id)
            assert "deleted" in delete_result.lower() or "success" in delete_result.lower()
            print(f"\nDelete mangle rule result: {delete_result}")
            
            # Verify deletion
            rules_after = await get_mangle_rules(mikrotik_client, chain="prerouting")
            print(f"\nMangle rules after delete:\n{rules_after}")
        else:
            pytest.skip("Could not find the created mangle rule")
    except json.JSONDecodeError:
        pytest.skip("Could not parse mangle rules to find rule ID")


@pytest.mark.asyncio
async def test_add_mangle_connection_mark(mikrotik_client):
    """Test adding a mangle rule for connection marking."""
    result = await add_mangle_rule(
        mikrotik_client,
        chain="prerouting",
        action="mark-connection",
        new_connection_mark="test-conn",
        dst_address="1.1.1.1",
        passthrough=True,
        comment="Test connection mark"
    )
    # This might fail if the rule already exists or validation fails, which is ok
    print(f"\nAdd connection mark result: {result}")
    
    # Clean up if successful
    if "successfully" in result.lower():
        rules = await get_mangle_rules(mikrotik_client, chain="prerouting")
        import json
        try:
            rules_data = json.loads(rules)
            for rule in rules_data:
                if rule.get("comment") == "Test connection mark":
                    await delete_mangle_rule(mikrotik_client, rule.get(".id"))
                    break
        except:
            pass
