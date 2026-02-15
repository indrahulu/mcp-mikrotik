"""Shared test fixtures and utilities for pytest."""

import os
import pytest
import asyncio
from typing import AsyncGenerator
from dotenv import load_dotenv
from src.mcp_mikrotik.mikrotik_client import MikrotikClient


@pytest.fixture(scope="function")
async def mikrotik_client() -> AsyncGenerator[MikrotikClient, None]:
    """
    Create a Mikrotik client for each test with proper cleanup.

    Yields:
        MikrotikClient instance configured for testing
    """
    load_dotenv()

    # Validate required env vars
    host = os.getenv("MIKROTIK_HOST")
    password = os.getenv("MIKROTIK_PASSWORD")

    if not host or not password:
        pytest.skip("MIKROTIK_HOST and MIKROTIK_PASSWORD must be set in .env")

    client = MikrotikClient(
        host=host,
        username=os.getenv("MIKROTIK_USERNAME", "admin"),
        password=password,
        port=int(os.getenv("MIKROTIK_PORT", "443")),
        use_ssl=os.getenv("MIKROTIK_USE_SSL", "true").lower() == "true",
        verify_ssl=False,  # Disabled for testing with self-signed certs
        enable_rate_limit=False,  # Disable rate limiting for tests
    )

    try:
        yield client
    finally:
        # Ensure cleanup even if test fails
        await client.close()
