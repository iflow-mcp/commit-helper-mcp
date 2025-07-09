"""
Unit tests for plugin adapters.

Tests the plugin adapter system including field mapping and validation.
"""

import pytest
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from commitizen_mcp_connector.plugin_adapters import (
    ConventionalCommitsAdapter,
    GenericAdapter,
    PluginAdapterFactory
)


class TestConventionalCommitsAdapter:
    """Test the ConventionalCommitsAdapter."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.adapter = ConventionalCommitsAdapter()
    
    def test_map_fields_basic(self):
        """Test basic field mapping."""
        answers = {
            'type': 'feat',
            'subject': 'add new feature',
            'body': 'This is a test feature',
            'scope': 'api'
        }
        
        mapped = self.adapter.map_fields(answers)
        
        assert mapped['prefix'] == 'feat'
        assert mapped['subject'] == 'add new feature'
        assert mapped['body'] == 'This is a test feature'
        assert mapped['scope'] == 'api'
        assert mapped['footer'] == ''  # Should be filled with empty string
        assert mapped['is_breaking_change'] is False  # Should default to False
    
    def test_map_fields_with_breaking_change(self):
        """Test field mapping with breaking change."""
        answers = {
            'type': 'feat',
            'subject': 'add breaking feature',
            'breaking': True
        }
        
        mapped = self.adapter.map_fields(answers)
        
        assert mapped['prefix'] == 'feat'
        assert mapped['subject'] == 'add breaking feature'
        assert mapped['is_breaking_change'] is True
        assert mapped['body'] == ''
        assert mapped['scope'] == ''
        assert mapped['footer'] == ''
    
    def test_map_fields_with_prefix_instead_of_type(self):
        """Test field mapping when 'prefix' is used instead of 'type'."""
        answers = {
            'prefix': 'fix',
            'subject': 'resolve bug',
            'footer': 'Closes #123'
        }
        
        mapped = self.adapter.map_fields(answers)
        
        assert mapped['prefix'] == 'fix'
        assert mapped['subject'] == 'resolve bug'
        assert mapped['footer'] == 'Closes #123'
        assert mapped['body'] == ''
        assert mapped['scope'] == ''
        assert mapped['is_breaking_change'] is False
    
    def test_validate_message_valid_formats(self):
        """Test validation with valid conventional commit messages."""
        valid_messages = [
            'feat: add new feature',
            'fix: resolve authentication bug',
            'docs: update README',
            'style: format code',
            'refactor: restructure user module',
            'perf: improve query performance',
            'test: add unit tests',
            'build: update dependencies',
            'ci: add GitHub Actions',
            'chore: update config',
            'revert: revert previous commit',
            'feat(api): add new endpoint',
            'fix(auth): resolve login issue'
        ]
        
        for message in valid_messages:
            assert self.adapter.validate_message(message), f"Message should be valid: {message}"
    
    def test_validate_message_invalid_formats(self):
        """Test validation with invalid commit messages."""
        invalid_messages = [
            '',  # Empty message
            'invalid message format',  # No type
            'feat:',  # Missing subject
            'FEAT: add feature',  # Wrong case
            'feature: add new feature',  # Invalid type
            'feat add feature',  # Missing colon
        ]
        
        for message in invalid_messages:
            assert not self.adapter.validate_message(message), f"Message should be invalid: {message}"
    
    def test_get_validation_pattern(self):
        """Test getting the validation pattern."""
        pattern = self.adapter.get_validation_pattern()
        
        assert isinstance(pattern, str)
        assert len(pattern) > 0
        assert 'feat|fix|docs' in pattern  # Should contain commit types


class TestGenericAdapter:
    """Test the GenericAdapter."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.adapter = GenericAdapter()
    
    def test_map_fields_passthrough(self):
        """Test that generic adapter passes through fields."""
        answers = {
            'type': 'custom',
            'subject': 'custom message',
            'custom_field': 'custom value'
        }
        
        mapped = self.adapter.map_fields(answers)
        
        assert mapped['type'] == 'custom'
        assert mapped['subject'] == 'custom message'
        assert mapped['custom_field'] == 'custom value'
        # Should add common fields if missing
        assert 'prefix' in mapped
        assert 'body' in mapped
        assert 'scope' in mapped
        assert 'footer' in mapped
    
    def test_validate_message_basic(self):
        """Test basic validation (just checks if not empty)."""
        assert self.adapter.validate_message('any message')
        assert self.adapter.validate_message('feat: add feature')
        assert not self.adapter.validate_message('')
        assert not self.adapter.validate_message('   ')  # Whitespace only
    
    def test_get_validation_pattern_none(self):
        """Test that generic adapter returns None for pattern."""
        pattern = self.adapter.get_validation_pattern()
        assert pattern is None


class TestPluginAdapterFactory:
    """Test the PluginAdapterFactory."""
    
    def test_create_conventional_commits_adapter(self):
        """Test creating ConventionalCommitsAdapter."""
        adapter = PluginAdapterFactory.create_adapter('ConventionalCommitsCz')
        assert isinstance(adapter, ConventionalCommitsAdapter)
        
        adapter = PluginAdapterFactory.create_adapter('Cz')
        assert isinstance(adapter, ConventionalCommitsAdapter)
        
        adapter = PluginAdapterFactory.create_adapter('ConventionalCommits')
        assert isinstance(adapter, ConventionalCommitsAdapter)
    
    def test_create_generic_adapter_for_unknown_plugin(self):
        """Test creating GenericAdapter for unknown plugins."""
        adapter = PluginAdapterFactory.create_adapter('UnknownPlugin')
        assert isinstance(adapter, GenericAdapter)
        
        adapter = PluginAdapterFactory.create_adapter('CustomCz')
        assert isinstance(adapter, GenericAdapter)
    
    def test_get_supported_plugins(self):
        """Test getting list of supported plugins."""
        supported = PluginAdapterFactory.get_supported_plugins()
        
        assert isinstance(supported, list)
        assert 'ConventionalCommitsCz' in supported
        assert 'Cz' in supported
        assert 'ConventionalCommits' in supported
        assert len(supported) >= 3


class TestPluginAdapterIntegration:
    """Integration tests for plugin adapters."""
    
    def test_conventional_commits_full_workflow(self):
        """Test full workflow with ConventionalCommitsAdapter."""
        adapter = ConventionalCommitsAdapter()
        
        # Test field mapping
        answers = {
            'type': 'feat',
            'subject': 'add user authentication',
            'body': 'Implement JWT-based authentication',
            'scope': 'auth',
            'breaking': False,
            'footer': 'Closes #123'
        }
        
        mapped = adapter.map_fields(answers)
        
        # Verify all required fields are present
        required_fields = ['prefix', 'subject', 'body', 'scope', 'footer', 'is_breaking_change']
        for field in required_fields:
            assert field in mapped
        
        # Test that a properly formatted message validates
        test_message = 'feat(auth): add user authentication'
        assert adapter.validate_message(test_message)
        
        # Test that an improperly formatted message doesn't validate
        bad_message = 'add user authentication'
        assert not adapter.validate_message(bad_message)
    
    def test_adapter_factory_consistency(self):
        """Test that factory creates consistent adapters."""
        adapter1 = PluginAdapterFactory.create_adapter('ConventionalCommitsCz')
        adapter2 = PluginAdapterFactory.create_adapter('ConventionalCommitsCz')
        
        # Should be same type
        assert type(adapter1) == type(adapter2)
        
        # Should have same validation pattern
        assert adapter1.get_validation_pattern() == adapter2.get_validation_pattern()
        
        # Should map fields the same way
        test_answers = {'type': 'test', 'subject': 'test message'}
        mapped1 = adapter1.map_fields(test_answers)
        mapped2 = adapter2.map_fields(test_answers)
        
        assert mapped1 == mapped2
