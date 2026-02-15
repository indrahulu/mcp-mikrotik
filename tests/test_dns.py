"""Tests for DNS management tools."""

import pytest
from src.mcp_mikrotik.tools.dns import (
    get_dns_settings,
    update_dns_servers,
    get_dns_cache,
    flush_dns_cache
)


@pytest.mark.asyncio
async def test_get_dns_settings(mikrotik_client):
    """Test getting DNS settings."""
    result = await get_dns_settings(mikrotik_client)
    assert isinstance(result, str)
    assert len(result) > 0
    print(f"\nDNS Settings:\n{result}")


@pytest.mark.asyncio
async def test_update_dns_servers(mikrotik_client):
    """Test updating DNS servers using set_config method."""
    # Get current settings first
    current = await get_dns_settings(mikrotik_client)
    print(f"\nCurrent DNS settings:\n{current}")
    
    # Update with common public DNS
    result = await update_dns_servers(mikrotik_client, "8.8.8.8,8.8.4.4", allow_remote_requests=False)
    assert "successfully" in result.lower()
    print(f"\nUpdate result: {result}")
    
    # Verify the change
    updated = await get_dns_settings(mikrotik_client)
    print(f"\nUpdated DNS settings:\n{updated}")
    assert "8.8.8.8" in updated or "8.8.4.4" in updated


@pytest.mark.asyncio
async def test_get_dns_cache(mikrotik_client):
    """Test getting DNS cache entries."""
    result = await get_dns_cache(mikrotik_client)
    assert isinstance(result, str)
    # Cache might be empty, which is valid
    print(f"\nDNS Cache:\n{result}")


@pytest.mark.asyncio
async def test_get_dns_cache_with_filter(mikrotik_client):
    """Test getting DNS cache with name filter."""
    # Try to get cache for a common domain
    result = await get_dns_cache(mikrotik_client, name="google.com")
    assert isinstance(result, str)
    print(f"\nDNS Cache for 'google.com':\n{result}")


@pytest.mark.asyncio
async def test_flush_dns_cache(mikrotik_client):
    """Test flushing DNS cache."""
    result = await flush_dns_cache(mikrotik_client)
    assert "flush" in result.lower() or "success" in result.lower()
    print(f"\nFlush result: {result}")
    
    # Verify cache is cleared
    cache = await get_dns_cache(mikrotik_client)
    print(f"\nCache after flush:\n{cache}")
