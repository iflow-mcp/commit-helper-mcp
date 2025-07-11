"""
Test Fixtures Package

This package contains all test fixtures for the Commit Helper MCP test suite.
"""

# Import all fixtures to make them available
from .git_repositories import (
    temp_git_repo,
    git_repo_with_commits,
    git_repo_with_staged_files,
)
from .commitizen_configs import (
    conventional_commits_config,
    custom_plugin_config,
    invalid_config,
)
from .mock_services import (
    mock_commitizen_service,
    mock_git_service,
    mock_mcp_server,
)
from .test_data import (
    sample_commit_messages,
    sample_git_status,
    sample_mcp_responses,
)

__all__ = [
    # Git repository fixtures
    "temp_git_repo",
    "git_repo_with_commits",
    "git_repo_with_staged_files",
    # Configuration fixtures
    "conventional_commits_config",
    "custom_plugin_config",
    "invalid_config",
    # Mock service fixtures
    "mock_commitizen_service",
    "mock_git_service",
    "mock_mcp_server",
    # Test data fixtures
    "sample_commit_messages",
    "sample_git_status",
    "sample_mcp_responses",
]
