"""Tests for BaseHandler class and utilities."""

import pytest
from typing import Any, Dict
from unittest.mock import AsyncMock, MagicMock
from mcp.types import TextContent

from src.mcp_mikrotik.base_handler import BaseHandler
from src.mcp_mikrotik.mikrotik_client import MikrotikClient
from src.mcp_mikrotik.exceptions import MikrotikError


@pytest.fixture
def mock_client() -> MikrotikClient:
    """Create a mock MikrotikClient for testing."""
    return MagicMock(spec=MikrotikClient)


@pytest.fixture
def handler(mock_client: MikrotikClient) -> BaseHandler:
    """Create a BaseHandler instance with mock client."""
    return BaseHandler(mock_client)


class TestBaseHandlerInit:
    """Tests for BaseHandler initialization."""

    def test_initialization(self, mock_client: MikrotikClient) -> None:
        """Test BaseHandler can be initialized with a client."""
        handler = BaseHandler(mock_client)
        assert handler.client == mock_client


class TestErrorHandling:
    """Tests for error handling methods."""

    def test_handle_error(self, handler: BaseHandler) -> None:
        """Test error handling creates proper response."""
        error = Exception("Test error")
        result = handler.handle_error(error, "test operation")

        assert isinstance(result, list)
        assert len(result) == 1
        assert isinstance(result[0], TextContent)
        assert "❌" in result[0].text
        assert "test operation" in result[0].text
        assert "Test error" in result[0].text

    def test_handle_error_default_operation(self, handler: BaseHandler) -> None:
        """Test error handling with default operation name."""
        error = Exception("Test error")
        result = handler.handle_error(error)

        assert "operation" in result[0].text


class TestResponseCreation:
    """Tests for response creation methods."""

    def test_create_response(self, handler: BaseHandler) -> None:
        """Test creating standard response."""
        result = handler.create_response("Test content")

        assert isinstance(result, list)
        assert len(result) == 1
        assert isinstance(result[0], TextContent)
        assert result[0].text == "Test content"

    def test_success_message(self, handler: BaseHandler) -> None:
        """Test success message creation."""
        result = handler.success_message("Operation completed")

        assert isinstance(result, list)
        assert len(result) == 1
        assert "✅" in result[0].text
        assert "Operation completed" in result[0].text


class TestFormatting:
    """Tests for formatting helper methods."""

    def test_format_table_row(self, handler: BaseHandler) -> None:
        """Test formatting a table row."""
        data = {"name": "eth1", "type": "ether", "status": "running"}
        fields = ["name", "type", "status"]

        result = handler.format_table_row(data, fields)

        assert "eth1" in result
        assert "ether" in result
        assert "running" in result
        assert " | " in result

    def test_format_table_row_missing_field(self, handler: BaseHandler) -> None:
        """Test formatting with missing field."""
        data = {"name": "eth1"}
        fields = ["name", "missing_field"]

        result = handler.format_table_row(data, fields)

        assert "eth1" in result
        assert "N/A" in result

    def test_format_list_empty(self, handler: BaseHandler) -> None:
        """Test formatting empty list."""
        result = handler.format_list([], "Test Title", "No items")

        assert result == "No items"

    def test_format_list_with_items(self, handler: BaseHandler) -> None:
        """Test formatting list with items."""
        items = [{"id": "1"}, {"id": "2"}, {"id": "3"}]
        result = handler.format_list(items, "Test Items")

        assert "Test Items" in result
        assert "{'id': '1'}" in result
        assert "{'id': '2'}" in result
        assert "{'id': '3'}" in result

    def test_format_list_with_limit(self, handler: BaseHandler) -> None:
        """Test formatting list with item limit."""
        items = [{"id": str(i)} for i in range(10)]
        result = handler.format_list(items, "Test Items", max_items=5)

        assert "Test Items" in result
        assert "5 more items" in result

    def test_format_key_value(self, handler: BaseHandler) -> None:
        """Test formatting key-value pairs."""
        data = {"board-name": "RB750", "cpu_count": "4"}
        result = handler.format_key_value(data)

        assert "Board Name: RB750" in result
        assert "Cpu Count: 4" in result

    def test_format_key_value_custom_indent(self, handler: BaseHandler) -> None:
        """Test key-value formatting with custom indent."""
        data = {"key": "value"}
        result = handler.format_key_value(data, indent="    ")

        assert result.startswith("    ")


class TestSafeGet:
    """Tests for safe dictionary access."""

    def test_safe_get_existing_key(self, handler: BaseHandler) -> None:
        """Test getting existing key."""
        data = {"key": "value"}
        result = handler.safe_get(data, "key")

        assert result == "value"

    def test_safe_get_missing_key(self, handler: BaseHandler) -> None:
        """Test getting missing key returns default."""
        data: Dict[str, Any] = {}
        result = handler.safe_get(data, "missing")

        assert result == "N/A"

    def test_safe_get_custom_default(self, handler: BaseHandler) -> None:
        """Test custom default value."""
        data: Dict[str, Any] = {}
        result = handler.safe_get(data, "missing", "CUSTOM")

        assert result == "CUSTOM"

    def test_safe_get_none_value(self, handler: BaseHandler) -> None:
        """Test getting None value."""
        data = {"key": None}
        result = handler.safe_get(data, "key")

        assert result == "N/A"


class TestSafeAPICall:
    """Tests for safe API call wrapper."""

    @pytest.mark.asyncio
    async def test_safe_api_call_success(self, handler: BaseHandler) -> None:
        """Test successful API call."""
        async def mock_api_func() -> str:
            return "success"

        success, result = await handler.safe_api_call("test", mock_api_func)

        assert success is True
        assert result == "success"

    @pytest.mark.asyncio
    async def test_safe_api_call_failure(self, handler: BaseHandler) -> None:
        """Test failed API call."""
        async def mock_api_func() -> None:
            raise Exception("API error")

        success, result = await handler.safe_api_call("test operation", mock_api_func)

        assert success is False
        assert "Error during test operation" in result
        assert "API error" in result

    @pytest.mark.asyncio
    async def test_safe_api_call_with_args(self, handler: BaseHandler) -> None:
        """Test API call with arguments."""
        async def mock_api_func(arg1: str, arg2: int) -> str:
            return f"{arg1}-{arg2}"

        success, result = await handler.safe_api_call("test", mock_api_func, "value", 42)

        assert success is True
        assert result == "value-42"

    @pytest.mark.asyncio
    async def test_safe_api_call_with_kwargs(self, handler: BaseHandler) -> None:
        """Test API call with keyword arguments."""
        async def mock_api_func(key: str = "default") -> str:
            return key

        success, result = await handler.safe_api_call("test", mock_api_func, key="custom")

        assert success is True
        assert result == "custom"


class TestFormatBoolean:
    """Tests for boolean formatting."""

    def test_format_boolean_true(self, handler: BaseHandler) -> None:
        """Test formatting True boolean."""
        assert handler.format_boolean(True) == "Yes"
        assert handler.format_boolean(True, "Enabled", "Disabled") == "Enabled"

    def test_format_boolean_false(self, handler: BaseHandler) -> None:
        """Test formatting False boolean."""
        assert handler.format_boolean(False) == "No"
        assert handler.format_boolean(False, "Enabled", "Disabled") == "Disabled"

    def test_format_boolean_string_true(self, handler: BaseHandler) -> None:
        """Test formatting string 'true'."""
        assert handler.format_boolean("true") == "Yes"
        assert handler.format_boolean("yes") == "Yes"

    def test_format_boolean_string_false(self, handler: BaseHandler) -> None:
        """Test formatting string 'false'."""
        assert handler.format_boolean("false") == "No"
        assert handler.format_boolean("no") == "No"

    def test_format_boolean_other(self, handler: BaseHandler) -> None:
        """Test formatting other values."""
        assert handler.format_boolean("random") == "No"
        assert handler.format_boolean(None) == "No"


class TestFormatStatusIcon:
    """Tests for status icon formatting."""

    def test_status_icon_enabled(self, handler: BaseHandler) -> None:
        """Test icon for enabled item."""
        assert handler.format_status_icon(disabled=False, offline=False) == "🟢"

    def test_status_icon_disabled(self, handler: BaseHandler) -> None:
        """Test icon for disabled item."""
        assert handler.format_status_icon(disabled=True, offline=False) == "🔴"

    def test_status_icon_offline(self, handler: BaseHandler) -> None:
        """Test icon for offline item."""
        assert handler.format_status_icon(disabled=False, offline=True) == "⚫"
        assert handler.format_status_icon(disabled=True, offline=True) == "⚫"  # Offline takes precedence
