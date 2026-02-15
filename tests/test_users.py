"""Tests for Phase 3 user management tools."""

import pytest


@pytest.mark.asyncio
async def test_list_users(mikrotik_client):
    """Test listing router users."""
    users = await mikrotik_client.get("user")
    
    assert isinstance(users, list)
    assert len(users) > 0
    
    print(f"✓ Found {len(users)} user(s)")
    if users:
        print(f"   Sample: {users[0].get('name')}")


@pytest.mark.asyncio
async def test_add_user(mikrotik_client):
    """Test adding a new user."""
    test_user = {
        "name": "mcp_test_user",
        "password": "Test@123",
        "group": "read",
        "comment": "MCP_TEST_DELETE_ME"
    }
    
    result = await mikrotik_client.post("user/add", test_user)
    user_id = result.get('ret')
    
    assert user_id is not None
    assert user_id.startswith('*')
    
    print(f"✓ Created test user ID: {user_id}")
    print(f"   Username: {test_user['name']}")
    print(f"   Group: {test_user['group']}")
    
    # Cleanup
    await mikrotik_client.delete(f"user/{user_id}")


@pytest.mark.asyncio
async def test_delete_user(mikrotik_client):
    """Test deleting a user."""
    # Create test user first
    test_user = {
        "name": "mcp_test_delete_user",
        "password": "DeleteMe123",
        "group": "read",
        "comment": "MCP_TEST_DELETE_NOW"
    }
    
    result = await mikrotik_client.post("user/add", test_user)
    user_id = result.get('ret')
    
    # Delete it
    await mikrotik_client.delete(f"user/{user_id}")
    
    # Verify deletion
    users = await mikrotik_client.get("user")
    deleted = not any(u.get('.id') == user_id for u in users)
    
    assert deleted
    print(f"✓ User deleted successfully")
