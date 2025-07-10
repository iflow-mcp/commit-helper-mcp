"""
Mock Service Fixtures

Provides mock implementations of services for testing.
"""

import pytest
from unittest.mock import Mock, MagicMock
from typing import Dict, Any


@pytest.fixture
def mock_commitizen_service():
    """Mock CommitzenService for testing."""
    service = Mock()
    service.generate_message.return_value = "feat: add new feature"
    service.validate_message.return_value = True
    service.get_commit_types.return_value = [
        {"name": "feat", "value": "feat"},
        {"name": "fix", "value": "fix"}
    ]
    service.git_enabled = True
    return service


@pytest.fixture
def mock_git_service():
    """Mock GitService for testing."""
    service = Mock()
    service.is_git_project.return_value = True
    service.is_staging_clean.return_value = False
    service.get_staged_files.return_value = ["test.py"]
    service.preview_commit.return_value = {
        "success": True,
        "staged_files": ["test.py"],
        "would_execute": True
    }
    return service


@pytest.fixture
def mock_mcp_server():
    """Mock MCP server for testing."""
    server = Mock()
    server._tools = {}
    server._resources = {}
    return server
