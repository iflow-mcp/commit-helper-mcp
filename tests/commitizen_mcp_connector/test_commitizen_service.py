#!/usr/bin/env python3
"""
Test script for CommitzenService

Pytest-compatible tests to verify the service works correctly.
"""

import logging
import pytest
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from commitizen_mcp_connector.commitizen_service import CommitzenService


@pytest.fixture
def service():
    """Fixture to provide a CommitzenService instance."""
    return CommitzenService()


def test_service_initialization():
    """Test service initialization."""
    service = CommitzenService()
    assert service is not None
    assert hasattr(service, 'config')
    assert hasattr(service, 'committer')


def test_get_info(service):
    """Test getting plugin information."""
    info = service.get_info()
    assert isinstance(info, dict)
    assert 'plugin_name' in info
    assert 'plugin_module' in info
    assert 'config' in info
    assert 'capabilities' in info
    
    # Check capabilities structure
    capabilities = info['capabilities']
    assert isinstance(capabilities, dict)
    assert 'has_questions' in capabilities
    assert 'has_message' in capabilities
    assert 'has_pattern' in capabilities
    assert 'has_example' in capabilities
    assert 'has_schema' in capabilities


def test_get_example(service):
    """Test getting example commit message."""
    example = service.get_example()
    assert isinstance(example, str)
    assert len(example) > 0


def test_get_questions(service):
    """Test getting interactive questions."""
    questions = service.get_questions()
    assert isinstance(questions, list)
    
    # If questions exist, check their structure
    for question in questions:
        assert isinstance(question, dict)
        # Questions should have at least a name
        if 'name' in question:
            assert isinstance(question['name'], str)


def test_get_commit_types(service):
    """Test extracting commit types."""
    commit_types = service.get_commit_types()
    assert isinstance(commit_types, list)
    
    # If commit types exist, check their structure
    for commit_type in commit_types:
        assert isinstance(commit_type, dict)
        assert 'name' in commit_type
        assert 'value' in commit_type
        assert isinstance(commit_type['name'], str)
        assert isinstance(commit_type['value'], str)


def test_get_schema(service):
    """Test getting commit message schema."""
    schema = service.get_schema()
    assert isinstance(schema, dict)


def test_message_generation_and_validation(service):
    """Test message generation and validation with sample answers."""
    questions = service.get_questions()
    
    if not questions:
        pytest.skip("No questions available for message generation test")
    
    # Create sample answers based on questions
    sample_answers = {}
    
    for question in questions:
        name = question.get('name')
        if not name:
            continue
            
        if name == 'prefix' and 'choices' in question:
            # Use first choice for prefix
            choices = question['choices']
            if choices:
                choice = choices[0]
                if isinstance(choice, dict):
                    sample_answers[name] = choice.get('value', choice.get('name', 'feat'))
                else:
                    sample_answers[name] = str(choice)
            else:
                sample_answers[name] = 'feat'
        elif name == 'subject':
            sample_answers[name] = 'add test functionality'
        elif name == 'scope':
            sample_answers[name] = 'test'
        elif name == 'body':
            sample_answers[name] = 'This is a test commit message body'
        elif name == 'is_breaking_change':
            sample_answers[name] = False
        elif name == 'footer':
            sample_answers[name] = ''
        else:
            # Default values for other question types
            question_type = question.get('type', 'input')
            if question_type == 'confirm':
                sample_answers[name] = False
            elif question_type == 'list' and 'choices' in question:
                choices = question['choices']
                if choices:
                    choice = choices[0]
                    if isinstance(choice, dict):
                        sample_answers[name] = choice.get('value', choice.get('name', ''))
                    else:
                        sample_answers[name] = str(choice)
            else:
                sample_answers[name] = 'test value'
    
    # Test message generation
    message = service.generate_message(sample_answers)
    assert isinstance(message, str)
    assert len(message) > 0
    
    # Test message validation
    is_valid = service.validate_message(message)
    assert isinstance(is_valid, bool)


def test_refresh_config(service):
    """Test configuration refresh."""
    # This should not raise an exception
    service.refresh_config()
    
    # Service should still be functional after refresh
    info = service.get_info()
    assert isinstance(info, dict)


if __name__ == "__main__":
    # Setup logging for standalone execution
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run pytest programmatically
    pytest.main([__file__, "-v"])
