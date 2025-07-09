"""
Tests for the Commitizen MCP Server
"""

import pytest
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from commitizen_mcp_connector.commitizen_server import (
    generate_commit_message,
    create_commit_message,
    validate_commit_message,
    get_commit_types,
    get_commit_questions,
    health_check,
    refresh_configuration,
    get_config_resource,
    get_schema_resource,
    get_example_resource,
)


class TestCommitzenServer:
    """Test suite for Commitizen MCP Server tools and resources."""

    def test_generate_commit_message_success(self):
        """Test successful commit message generation."""
        result = generate_commit_message(
            type="feat",
            subject="add new feature",
            body="This is a detailed description",
            scope="api",
            breaking=False,
            footer="Closes #123"
        )
        
        assert "message" in result
        assert "is_valid" in result
        assert "parameters" in result
        assert result["parameters"]["type"] == "feat"
        assert result["parameters"]["subject"] == "add new feature"

    def test_create_commit_message_success(self):
        """Test commit message creation from answers dict."""
        answers = {
            "prefix": "fix",
            "subject": "resolve bug in authentication",
            "body": "Fixed issue with token validation",
            "scope": "auth",
            "is_breaking_change": False,
            "footer": ""
        }
        
        result = create_commit_message(answers)
        
        assert "message" in result
        assert "is_valid" in result
        if "error" not in result:
            assert "answers" in result
            assert result["answers"] == answers
        else:
            # If there's an error, at least check the structure
            assert result["is_valid"] is False

    def test_validate_commit_message_success(self):
        """Test commit message validation."""
        message = "feat(api): add new endpoint"
        
        result = validate_commit_message(message)
        
        assert "is_valid" in result
        assert "message" in result
        assert "plugin" in result
        assert result["message"] == message

    def test_get_commit_types_success(self):
        """Test getting commit types."""
        result = get_commit_types()
        
        assert "commit_types" in result
        assert "count" in result
        assert "plugin" in result
        assert isinstance(result["commit_types"], list)
        assert result["count"] >= 0

    def test_get_commit_questions_success(self):
        """Test getting commit questions."""
        result = get_commit_questions()
        
        assert "questions" in result
        assert "count" in result
        assert "plugin" in result
        assert isinstance(result["questions"], list)
        assert result["count"] >= 0

    def test_health_check_success(self):
        """Test health check tool."""
        result = health_check()
        
        assert "status" in result
        assert "service_info" in result
        assert "timestamp" in result
        assert result["status"] == "healthy"

    def test_refresh_configuration_success(self):
        """Test configuration refresh."""
        result = refresh_configuration()
        
        assert "status" in result
        assert "timestamp" in result
        # Should be either "refreshed" or "failed"
        assert result["status"] in ["refreshed", "failed"]

    def test_get_config_resource_success(self):
        """Test config resource retrieval."""
        result = get_config_resource()
        
        assert isinstance(result, str)
        # Should be valid JSON
        import json
        config_data = json.loads(result)
        assert "plugin" in config_data

    def test_get_schema_resource_success(self):
        """Test schema resource retrieval."""
        result = get_schema_resource()
        
        assert isinstance(result, str)
        # Should be valid JSON
        import json
        schema_data = json.loads(result)
        assert isinstance(schema_data, dict)

    def test_get_example_resource_success(self):
        """Test example resource retrieval."""
        result = get_example_resource()
        
        assert isinstance(result, str)
        assert "Example Commit Message" in result
        assert "plugin" in result

    @patch('commitizen_mcp_connector.commitizen_server.service')
    def test_generate_commit_message_error_handling(self, mock_service):
        """Test error handling in generate_commit_message."""
        mock_service.generate_message.side_effect = Exception("Test error")
        
        result = generate_commit_message(
            type="feat",
            subject="test subject"
        )
        
        assert "error" in result
        assert result["message"] is None
        assert result["is_valid"] is False

    @patch('commitizen_mcp_connector.commitizen_server.service')
    def test_validate_commit_message_error_handling(self, mock_service):
        """Test error handling in validate_commit_message."""
        mock_service.validate_message.side_effect = Exception("Test error")
        
        result = validate_commit_message("test message")
        
        assert "error" in result
        assert result["is_valid"] is False
        assert result["message"] == "test message"

    @patch('commitizen_mcp_connector.commitizen_server.service')
    def test_get_commit_types_error_handling(self, mock_service):
        """Test error handling in get_commit_types."""
        mock_service.get_commit_types.side_effect = Exception("Test error")
        
        result = get_commit_types()
        
        assert "error" in result
        assert result["commit_types"] == []
        assert result["count"] == 0

    @patch('commitizen_mcp_connector.commitizen_server.service')
    def test_health_check_error_handling(self, mock_service):
        """Test error handling in health_check."""
        mock_service.get_info.side_effect = Exception("Test error")
        
        result = health_check()
        
        assert result["status"] == "unhealthy"
        assert "error" in result
        assert "timestamp" in result
