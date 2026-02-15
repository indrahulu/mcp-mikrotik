"""Tests for Phase 3 VPN management tools."""

import pytest


@pytest.mark.asyncio
async def test_get_ppp_active(mikrotik_client):
    """Test listing active VPN sessions."""
    active = await mikrotik_client.get("ppp/active")
    
    assert isinstance(active, list)
    
    print(f"✓ Found {len(active)} active session(s)")
    if active:
        s = active[0]
        print(f"   Sample: {s.get('name')} - {s.get('address')}")


@pytest.mark.asyncio
async def test_get_ppp_secrets(mikrotik_client):
    """Test listing VPN user accounts."""
    secrets = await mikrotik_client.get("ppp/secret")
    
    assert isinstance(secrets, list)
    
    print(f"✓ Found {len(secrets)} VPN user(s)")
    if secrets:
        print(f"   Sample: {secrets[0].get('name')}")
