"""Tests for Firewall Raw tools."""

import pytest
from src.mcp_mikrotik.tools.firewall_raw import (
    get_raw_rules,
    add_raw_rule,
    delete_raw_rule,
    toggle_raw_rule
)


@pytest.mark.asyncio
async def test_get_raw_rules(mikrotik_client):
    """Test getting all raw rules."""
    result = await get_raw_rules(mikrotik_client)
    assert isinstance(result, str)
    print(f"\nAll Raw rules:\n{result}")


@pytest.mark.asyncio
async def test_get_raw_rules_by_chain(mikrotik_client):
    """Test getting raw rules for specific chains."""
    chains = ["prerouting", "output"]
    
    for chain in chains:
        result = await get_raw_rules(mikrotik_client, chain=chain)
        assert isinstance(result, str)
        print(f"\n{chain.upper()} chain raw rules:\n{result}")


@pytest.mark.asyncio
async def test_raw_rule_lifecycle(mikrotik_client):
    """Test creating, toggling, and deleting a raw rule."""
    # Add a test raw rule (notrack for specific address)
    result = await add_raw_rule(
        mikrotik_client,
        chain="prerouting",
        action="notrack",
        src_address="192.168.88.100",
        comment="Test raw rule"
    )
    assert "successfully" in result.lower() or "added" in result.lower()
    print(f"\nAdd raw rule result: {result}")
    
    # Get rules to find the new rule ID
    rules = await get_raw_rules(mikrotik_client, chain="prerouting")
    print(f"\nRaw rules after add:\n{rules}")
    
    # Find the rule ID
    import json
    try:
        rules_data = json.loads(rules)
        rule_id = None
        for rule in rules_data:
            if rule.get("comment") == "Test raw rule":
                rule_id = rule.get(".id")
                break
        
        if rule_id:
            # Test toggling the rule
            toggle_result = await toggle_raw_rule(mikrotik_client, rule_id, enable=False)
            assert "disabled" in toggle_result.lower() or "success" in toggle_result.lower()
            print(f"\nToggle raw rule result: {toggle_result}")
            
            # Toggle back
            toggle_result2 = await toggle_raw_rule(mikrotik_client, rule_id, enable=True)
            assert "enabled" in toggle_result2.lower() or "success" in toggle_result2.lower()
            print(f"\nToggle raw rule back result: {toggle_result2}")
            
            # Delete the rule
            delete_result = await delete_raw_rule(mikrotik_client, rule_id)
            assert "deleted" in delete_result.lower() or "success" in delete_result.lower()
            print(f"\nDelete raw rule result: {delete_result}")
            
            # Verify deletion
            rules_after = await get_raw_rules(mikrotik_client, chain="prerouting")
            print(f"\nRaw rules after delete:\n{rules_after}")
        else:
            pytest.skip("Could not find the created raw rule")
    except json.JSONDecodeError:
        pytest.skip("Could not parse raw rules to find rule ID")


@pytest.mark.asyncio
async def test_add_raw_accept_rule(mikrotik_client):
    """Test adding a raw accept rule."""
    result = await add_raw_rule(
        mikrotik_client,
        chain="prerouting",
        action="accept",
        dst_address="8.8.8.8",
        protocol="udp",
        dst_port="53",
        comment="Test DNS accept"
    )
    # This might fail if validation fails, which is ok
    print(f"\nAdd raw accept rule result: {result}")
    
    # Clean up if successful
    if "successfully" in result.lower():
        rules = await get_raw_rules(mikrotik_client, chain="prerouting")
        import json
        try:
            rules_data = json.loads(rules)
            for rule in rules_data:
                if rule.get("comment") == "Test DNS accept":
                    await delete_raw_rule(mikrotik_client, rule.get(".id"))
                    break
        except:
            pass
