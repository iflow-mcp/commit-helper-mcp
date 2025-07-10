"""
Unit tests for plugin_config module in the configuration system.

Tests the PluginConfig class for managing Commitizen plugins.
"""

import pytest
from unittest.mock import patch, MagicMock

from commit_helper_mcp.config.plugin_config import PluginConfig


class TestPluginConfig:
    """Test suite for PluginConfig class."""
    
    @patch('commit_helper_mcp.config.plugin_config.factory.get_by_name')
    def test_plugin_config_initialization(self, mock_get_by_name):
        """Test PluginConfig initialization with valid plugin."""
        # Mock plugin
        mock_plugin = MagicMock()
        mock_plugin.name = "cz_conventional_commits"
        mock_plugin.schema = {"properties": {"type": {"type": "string"}}}
        mock_plugin.example = "feat: example message"
        mock_plugin.message_pattern = r"^(feat|fix|docs|style|refactor|test|chore)(\(.+\))?: .+"
        mock_plugin.bump_pattern = r"^(feat|fix|docs|style|refactor|test|chore)(\(.+\))?: .+"
        mock_plugin.bump_map = {"feat": "minor", "fix": "patch"}
        mock_plugin.questions = [{"name": "type", "type": "list"}]
        mock_get_by_name.return_value = mock_plugin
        
        # Initialize with plugin name
        config = PluginConfig("cz_conventional_commits")
        
        # Should initialize correctly
        assert config.plugin_name == "cz_conventional_commits"
        assert config.plugin is mock_plugin
        assert config.is_valid()
        
        # Should detect capabilities
        assert config.capabilities["has_questions"] is True
        assert config.capabilities["has_message"] is True
        assert config.capabilities["has_pattern"] is True
        assert config.capabilities["has_example"] is True
        assert config.capabilities["has_schema"] is True
        assert config.capabilities["has_bump_pattern"] is True
        assert config.capabilities["has_bump_map"] is True
    
    @patch('commit_helper_mcp.config.plugin_config.factory.get_by_name')
    def test_plugin_config_invalid_plugin(self, mock_get_by_name):
        """Test PluginConfig with invalid plugin name."""
        # Mock plugin not found
        mock_get_by_name.side_effect = ImportError("Plugin not found")
        
        # Initialize with invalid plugin name
        config = PluginConfig("nonexistent_plugin")
        
        # Should handle invalid plugin gracefully
        assert config.plugin_name == "nonexistent_plugin"
        assert config.plugin is None
        assert not config.is_valid()
        
        # Capabilities should all be False
        for capability in config.capabilities.values():
            assert capability is False
    
    @patch('commit_helper_mcp.config.plugin_config.factory.get_by_name')
    def test_plugin_config_partial_capabilities(self, mock_get_by_name):
        """Test PluginConfig with plugin that has partial capabilities."""
        # Mock plugin with partial capabilities
        mock_plugin = MagicMock()
        mock_plugin.name = "partial_plugin"
        mock_plugin.schema = None  # No schema
        mock_plugin.example = "example message"
        mock_plugin.message_pattern = None  # No pattern
        mock_plugin.bump_pattern = None  # No bump pattern
        mock_plugin.bump_map = None  # No bump map
        mock_plugin.questions = [{"name": "message", "type": "input"}]
        mock_get_by_name.return_value = mock_plugin
        
        # Initialize with plugin name
        config = PluginConfig("partial_plugin")
        
        # Should initialize correctly
        assert config.plugin_name == "partial_plugin"
        assert config.plugin is mock_plugin
        assert config.is_valid()
        
        # Should detect partial capabilities
        assert config.capabilities["has_questions"] is True
        assert config.capabilities["has_message"] is True  # Inferred from questions
        assert config.capabilities["has_pattern"] is False
        assert config.capabilities["has_example"] is True
        assert config.capabilities["has_schema"] is False
        assert config.capabilities["has_bump_pattern"] is False
        assert config.capabilities["has_bump_map"] is False
    
    @patch('commit_helper_mcp.config.plugin_config.factory.get_by_name')
    def test_get_schema(self, mock_get_by_name):
        """Test get_schema method."""
        # Mock plugin with schema
        mock_plugin = MagicMock()
        mock_plugin.schema = {"properties": {"type": {"type": "string"}}}
        mock_get_by_name.return_value = mock_plugin
        
        # Initialize with plugin name
        config = PluginConfig("cz_conventional_commits")
        
        # Get schema
        schema = config.get_schema()
        
        # Should return schema
        assert schema == {"properties": {"type": {"type": "string"}}}
        
        # Test with no schema
        mock_plugin.schema = None
        schema = config.get_schema()
        
        # Should return empty dict
        assert schema == {}
    
    @patch('commit_helper_mcp.config.plugin_config.factory.get_by_name')
    def test_get_example(self, mock_get_by_name):
        """Test get_example method."""
        # Mock plugin with example
        mock_plugin = MagicMock()
        mock_plugin.example = "feat: example message"
        mock_get_by_name.return_value = mock_plugin
        
        # Initialize with plugin name
        config = PluginConfig("cz_conventional_commits")
        
        # Get example
        example = config.get_example()
        
        # Should return example
        assert example == "feat: example message"
        
        # Test with no example
        mock_plugin.example = None
        example = config.get_example()
        
        # Should return empty string
        assert example == ""
    
    @patch('commit_helper_mcp.config.plugin_config.factory.get_by_name')
    def test_get_questions(self, mock_get_by_name):
        """Test get_questions method."""
        # Mock plugin with questions
        mock_plugin = MagicMock()
        mock_plugin.questions = [
            {"name": "type", "type": "list", "choices": ["feat", "fix"]},
            {"name": "subject", "type": "input"}
        ]
        mock_get_by_name.return_value = mock_plugin
        
        # Initialize with plugin name
        config = PluginConfig("cz_conventional_commits")
        
        # Get questions
        questions = config.get_questions()
        
        # Should return questions
        assert len(questions) == 2
        assert questions[0]["name"] == "type"
        assert questions[1]["name"] == "subject"
        
        # Test with no questions
        mock_plugin.questions = None
        questions = config.get_questions()
        
        # Should return empty list
        assert questions == []
    
    @patch('commit_helper_mcp.config.plugin_config.factory.get_by_name')
    def test_validate_message(self, mock_get_by_name):
        """Test validate_message method."""
        # Mock plugin with pattern
        mock_plugin = MagicMock()
        mock_plugin.message_pattern = r"^(feat|fix)(\(.+\))?: .+"
        mock_get_by_name.return_value = mock_plugin
        
        # Initialize with plugin name
        config = PluginConfig("cz_conventional_commits")
        
        # Validate valid message
        valid = config.validate_message("feat: valid message")
        assert valid is True
        
        # Validate invalid message
        valid = config.validate_message("invalid message")
        assert valid is False
        
        # Test with no pattern
        mock_plugin.message_pattern = None
        
        # Should always return True if no pattern
        valid = config.validate_message("any message")
        assert valid is True
