"""
Shared Test Fixtures

This package contains reusable fixtures for testing the Commit Helper MCP.
"""

from .git_repositories import *
from .commitizen_configs import *
from .mock_services import *
from .test_data import *

__all__ = [
    # Git repository fixtures
    'temp_git_repo',
    'git_repo_with_commits',
    'git_repo_with_staged_files',
    
    # Configuration fixtures
    'conventional_commits_config',
    'custom_plugin_config',
    'invalid_config',
    
    # Service mocks
    'mock_commitizen_service',
    'mock_git_service',
    'mock_mcp_server',
    
    # Test data
    'sample_commit_messages',
    'sample_git_status',
    'sample_mcp_responses'
]
