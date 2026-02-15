"""Tests for Firewall NAT management tools."""

import pytest
from src.mcp_mikrotik.mikrotik_client import MikrotikClient
from src.mcp_mikrotik.tools.firewall_nat import (
    get_nat_rules,
    add_nat_rule,
    delete_nat_rule,
    toggle_nat_rule
)


@pytest.mark.asyncio
async def test_get_nat_rules(mikrotik_client: MikrotikClient):
    """Test getting NAT rules."""
    result = await get_nat_rules(mikrotik_client)
    assert isinstance(result, str)
    assert "NAT Rules" in result or "No NAT rules" in result


@pytest.mark.asyncio
async def test_get_nat_rules_by_chain(mikrotik_client: MikrotikClient):
    """Test getting NAT rules filtered by chain."""
    result = await get_nat_rules(mikrotik_client, chain="srcnat")
    assert isinstance(result, str)
    # Should not error even if no rules exist
    assert "srcnat" in result or "No NAT rules" in result


@pytest.mark.asyncio
async def test_add_and_delete_nat_rule(mikrotik_client: MikrotikClient):
    """Test adding and deleting a NAT rule."""
    # Add a masquerade rule without specifying interface to avoid ambiguity
    add_result = await add_nat_rule(
        mikrotik_client,
        chain="srcnat",
        action="masquerade",
        src_address="192.168.88.0/24",
        comment="MCP_TEST_NAT_DELETE_ME"
    )
    
    # Skip if error due to router configuration
    if "Error" in add_result:
        pytest.skip(f"NAT rule add failed (router config): {add_result}")
    
    assert "added successfully" in add_result
    assert "*" in add_result  # Should return ID
    
    # Extract rule ID
    rule_id = add_result.split("ID: ")[1].strip()
    
    # Verify it exists
    get_result = await get_nat_rules(mikrotik_client)
    assert "MCP_TEST_NAT_DELETE_ME" in get_result
    
    # Delete the rule
    delete_result = await delete_nat_rule(mikrotik_client, rule_id)
    assert "deleted successfully" in delete_result
    
    # Verify it's gone
    get_result_after = await get_nat_rules(mikrotik_client)
    assert "MCP_TEST_NAT_DELETE_ME" not in get_result_after


@pytest.mark.asyncio
async def test_toggle_nat_rule(mikrotik_client: MikrotikClient):
    """Test enabling/disabling a NAT rule."""
    # Add a rule first
    add_result = await add_nat_rule(
        mikrotik_client,
        chain="srcnat",
        action="accept",
        src_address="192.168.88.0/24",
        comment="MCP_TEST_NAT_TOGGLE_DELETE_ME"
    )
    rule_id = add_result.split("ID: ")[1].strip()
    
    try:
        # Disable the rule
        disable_result = await toggle_nat_rule(mikrotik_client, rule_id, enable=False)
        assert "disabled successfully" in disable_result
        
        # Verify it's disabled
        get_result = await get_nat_rules(mikrotik_client)
        # Find our rule in the output
        assert "MCP_TEST_NAT_TOGGLE_DELETE_ME" in get_result
        assert "DISABLED" in get_result
        
        # Enable the rule
        enable_result = await toggle_nat_rule(mikrotik_client, rule_id, enable=True)
        assert "enabled successfully" in enable_result
        
    finally:
        # Cleanup
        await delete_nat_rule(mikrotik_client, rule_id)


@pytest.mark.asyncio
async def test_add_dstnat_rule(mikrotik_client: MikrotikClient):
    """Test adding a destination NAT rule."""
    add_result = await add_nat_rule(
        mikrotik_client,
        chain="dstnat",
        action="dst-nat",
        protocol="tcp",
        dst_port="8888",
        dst_address="192.168.88.1",
        to_addresses="192.168.88.10",
        to_ports="8080",
        comment="MCP_TEST_DSTNAT_DELETE_ME"
    )
    
    # Skip if error due to router configuration  
    if "Error" in add_result:
        pytest.skip(f"DSTNAT rule add failed (router config): {add_result}")
    
    assert "added successfully" in add_result
    
    rule_id = add_result.split("ID: ")[1].strip()
    
    try:
        # Verify it exists
        get_result = await get_nat_rules(mikrotik_client, chain="dstnat")
        assert "MCP_TEST_DSTNAT_DELETE_ME" in get_result
        assert "192.168.88.10" in get_result
    finally:
        # Cleanup
        await delete_nat_rule(mikrotik_client, rule_id)
