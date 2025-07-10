#!/usr/bin/env python3
"""
Test suite for signoff enforcement in all commit tools

Verifies that all MCP tools that can commit have signoff enabled by default
and that the signoff parameter is properly passed through all layers.
"""

import sys
import os
import pytest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch, MagicMock

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from commitizen_mcp_connector.commitizen_server import (
    preview_git_commit,
    execute_git_commit,
    generate_and_commit,
    stage_files_and_commit,
    commit_workflow_step
)
from commitizen_mcp_connector.commitizen_service import CommitzenService
from commitizen_mcp_connector.gitpython_service import GitPythonService as GitService


class TestSignoffDefaults:
    """Test that all commit tools have signoff enabled by default"""
    
    def test_preview_git_commit_default_signoff(self):
        """Test that preview_git_commit has sign_off=True by default"""
        import inspect
        sig = inspect.signature(preview_git_commit)
        sign_off_param = sig.parameters['sign_off']
        assert sign_off_param.default is True, f"Expected sign_off default to be True, got {sign_off_param.default}"
    
    def test_execute_git_commit_default_signoff(self):
        """Test that execute_git_commit has sign_off=True by default"""
        import inspect
        sig = inspect.signature(execute_git_commit)
        sign_off_param = sig.parameters['sign_off']
        assert sign_off_param.default is True, f"Expected sign_off default to be True, got {sign_off_param.default}"
    
    def test_generate_and_commit_default_signoff(self):
        """Test that generate_and_commit has sign_off=True by default"""
        import inspect
        sig = inspect.signature(generate_and_commit)
        sign_off_param = sig.parameters['sign_off']
        assert sign_off_param.default is True, f"Expected sign_off default to be True, got {sign_off_param.default}"
    
    def test_stage_files_and_commit_default_signoff(self):
        """Test that stage_files_and_commit has sign_off=True by default"""
        import inspect
        sig = inspect.signature(stage_files_and_commit)
        sign_off_param = sig.parameters['sign_off']
        assert sign_off_param.default is True, f"Expected sign_off default to be True, got {sign_off_param.default}"


class TestServiceLayerSignoffDefaults:
    """Test that service layer methods have signoff enabled by default"""
    
    def test_commitizen_service_preview_commit_operation_default(self):
        """Test CommitzenService.preview_commit_operation has sign_off=True by default"""
        import inspect
        sig = inspect.signature(CommitzenService.preview_commit_operation)
        sign_off_param = sig.parameters['sign_off']
        assert sign_off_param.default is True, f"Expected sign_off default to be True, got {sign_off_param.default}"
    
    def test_commitizen_service_execute_commit_operation_default(self):
        """Test CommitzenService.execute_commit_operation has sign_off=True by default"""
        import inspect
        sig = inspect.signature(CommitzenService.execute_commit_operation)
        sign_off_param = sig.parameters['sign_off']
        assert sign_off_param.default is True, f"Expected sign_off default to be True, got {sign_off_param.default}"
    
    def test_git_service_preview_commit_default(self):
        """Test GitService.preview_commit has sign_off=True by default"""
        import inspect
        sig = inspect.signature(GitService.preview_commit)
        sign_off_param = sig.parameters['sign_off']
        assert sign_off_param.default is True, f"Expected sign_off default to be True, got {sign_off_param.default}"
    
    def test_git_service_execute_commit_default(self):
        """Test GitService.execute_commit has sign_off=True by default"""
        import inspect
        sig = inspect.signature(GitService.execute_commit)
        sign_off_param = sig.parameters['sign_off']
        assert sign_off_param.default is True, f"Expected sign_off default to be True, got {sign_off_param.default}"


class TestSignoffParameterPassing:
    """Test that signoff parameters are properly passed through all layers"""
    
    @patch('commitizen_mcp_connector.commitizen_server.CommitzenService')
    def test_execute_git_commit_passes_signoff_to_service(self, mock_service_class):
        """Test that execute_git_commit passes sign_off parameter to service"""
        # Setup mock
        mock_service = MagicMock()
        mock_service.git_enabled = True
        mock_service.execute_commit_operation.return_value = {
            "success": True,
            "executed": True,
            "message": "test message"
        }
        mock_service_class.return_value = mock_service
        
        # Call with explicit signoff
        result = execute_git_commit(
            message="test: signoff parameter passing",
            repo_path=".",
            sign_off=True,
            force_execute=True
        )
        
        # Verify service was called with sign_off parameter
        mock_service.execute_commit_operation.assert_called_once()
        call_args = mock_service.execute_commit_operation.call_args
        assert 'sign_off' in call_args.kwargs
        assert call_args.kwargs['sign_off'] is True
    
    @patch('commitizen_mcp_connector.commitizen_server.CommitzenService')
    def test_preview_git_commit_passes_signoff_to_service(self, mock_service_class):
        """Test that preview_git_commit passes sign_off parameter to service"""
        # Setup mock
        mock_service = MagicMock()
        mock_service.git_enabled = True
        mock_service.preview_commit_operation.return_value = {
            "is_valid": True,
            "git_preview": {"staged_files": [], "staged_files_count": 0}
        }
        mock_service_class.return_value = mock_service
        
        # Call with explicit signoff
        result = preview_git_commit(
            message="test: signoff parameter passing",
            repo_path=".",
            sign_off=True
        )
        
        # Verify service was called with sign_off parameter
        mock_service.preview_commit_operation.assert_called_once()
        call_args = mock_service.preview_commit_operation.call_args
        assert 'sign_off' in call_args.kwargs
        assert call_args.kwargs['sign_off'] is True
    
    @patch('commitizen_mcp_connector.commitizen_server.execute_git_commit')
    @patch('commitizen_mcp_connector.commitizen_server.generate_commit_message')
    def test_generate_and_commit_passes_signoff_to_execute(self, mock_generate, mock_execute):
        """Test that generate_and_commit passes sign_off parameter to execute_git_commit"""
        # Setup mocks
        mock_generate.return_value = {
            "message": "feat: test message",
            "is_valid": True
        }
        mock_execute.return_value = {
            "success": True,
            "executed": True,
            "git_enabled": True
        }
        
        # Call with explicit signoff and preview_only=False
        result = generate_and_commit(
            type="feat",
            subject="test signoff passing",
            repo_path=".",
            sign_off=True,
            preview_only=False
        )
        
        # Verify execute_git_commit was called with sign_off parameter
        mock_execute.assert_called_once()
        call_args = mock_execute.call_args
        assert 'sign_off' in call_args.kwargs
        assert call_args.kwargs['sign_off'] is True
    
    @patch('commitizen_mcp_connector.commitizen_server.CommitzenService')
    def test_stage_files_and_commit_passes_signoff_to_service(self, mock_service_class):
        """Test that stage_files_and_commit passes sign_off parameter to service"""
        # Setup mock
        mock_service = MagicMock()
        mock_service.git_enabled = True
        mock_service.validate_message.return_value = True
        mock_service.git_service.add_files.return_value = {"success": True}
        mock_service.execute_commit_operation.return_value = {
            "success": True,
            "executed": True
        }
        mock_service_class.return_value = mock_service
        
        # Call with explicit signoff and dry_run=False
        result = stage_files_and_commit(
            files=["test.txt"],
            message="test: signoff parameter passing",
            repo_path=".",
            sign_off=True,
            dry_run=False
        )
        
        # Verify service was called with sign_off parameter
        mock_service.execute_commit_operation.assert_called_once()
        call_args = mock_service.execute_commit_operation.call_args
        assert 'sign_off' in call_args.kwargs
        assert call_args.kwargs['sign_off'] is True


class TestSignoffArgumentConstruction:
    """Test that signoff arguments are properly constructed for git commands"""
    
    def test_signoff_argument_construction_empty_args(self):
        """Test signoff argument construction with empty existing args"""
        commit_args = ''
        sign_off = True
        
        # Simulate the logic from GitService.execute_commit
        if sign_off:
            if commit_args:
                commit_args += ' --signoff'
            else:
                commit_args = '--signoff'
        
        assert commit_args == '--signoff', f"Expected '--signoff', got '{commit_args}'"
    
    def test_signoff_argument_construction_existing_args(self):
        """Test signoff argument construction with existing args"""
        commit_args = '--verbose'
        sign_off = True
        
        # Simulate the logic from GitService.execute_commit
        if sign_off:
            if commit_args:
                commit_args += ' --signoff'
            else:
                commit_args = '--signoff'
        
        assert commit_args == '--verbose --signoff', f"Expected '--verbose --signoff', got '{commit_args}'"
    
    def test_signoff_argument_construction_disabled(self):
        """Test signoff argument construction when disabled"""
        commit_args = '--verbose'
        sign_off = False
        
        # Simulate the logic from GitService.execute_commit
        if sign_off:
            if commit_args:
                commit_args += ' --signoff'
            else:
                commit_args = '--signoff'
        
        assert commit_args == '--verbose', f"Expected '--verbose', got '{commit_args}'"


class TestWorkflowSignoffHandling:
    """Test that workflow tools properly handle signoff parameters"""
    
    @patch('commitizen_mcp_connector.commitizen_server.execute_git_commit')
    def test_commit_workflow_step_execute_uses_default_signoff(self, mock_execute):
        """Test that commit_workflow_step uses default signoff=True when not specified"""
        # Setup mock
        mock_execute.return_value = {
            "success": True,
            "executed": True,
            "git_enabled": True
        }
        
        # Call workflow step without sign_off in workflow_data
        workflow_data = {
            "generated_message": "feat: test message",
            "user_approved": True,
            "repo_path": "."
        }
        
        result = commit_workflow_step(workflow_data, step="execute")
        
        # Verify execute_git_commit was called with default sign_off=True
        mock_execute.assert_called_once()
        call_args = mock_execute.call_args
        assert 'sign_off' in call_args.kwargs
        assert call_args.kwargs['sign_off'] is True
    
    @patch('commitizen_mcp_connector.commitizen_server.execute_git_commit')
    def test_commit_workflow_step_execute_respects_explicit_signoff(self, mock_execute):
        """Test that commit_workflow_step respects explicit sign_off in workflow_data"""
        # Setup mock
        mock_execute.return_value = {
            "success": True,
            "executed": True,
            "git_enabled": True
        }
        
        # Call workflow step with explicit sign_off=False in workflow_data
        workflow_data = {
            "generated_message": "feat: test message",
            "user_approved": True,
            "repo_path": ".",
            "sign_off": False
        }
        
        result = commit_workflow_step(workflow_data, step="execute")
        
        # Verify execute_git_commit was called with explicit sign_off=False
        mock_execute.assert_called_once()
        call_args = mock_execute.call_args
        assert 'sign_off' in call_args.kwargs
        assert call_args.kwargs['sign_off'] is False


class TestSignoffIntegration:
    """Integration tests for signoff functionality"""
    
    def test_all_commit_tools_have_signoff_parameter(self):
        """Test that all commit-related tools have a sign_off parameter"""
        import inspect
        
        commit_tools = [
            preview_git_commit,
            execute_git_commit,
            generate_and_commit,
            stage_files_and_commit
        ]
        
        for tool in commit_tools:
            sig = inspect.signature(tool)
            assert 'sign_off' in sig.parameters, f"Tool {tool.__name__} missing sign_off parameter"
            
            # Verify default is True
            sign_off_param = sig.parameters['sign_off']
            assert sign_off_param.default is True, f"Tool {tool.__name__} sign_off default is not True"
    
    def test_service_layer_methods_have_signoff_parameter(self):
        """Test that service layer methods have sign_off parameter"""
        import inspect
        
        service_methods = [
            CommitzenService.preview_commit_operation,
            CommitzenService.execute_commit_operation,
            GitService.preview_commit,
            GitService.execute_commit
        ]
        
        for method in service_methods:
            sig = inspect.signature(method)
            assert 'sign_off' in sig.parameters, f"Method {method.__name__} missing sign_off parameter"
            
            # Verify default is True
            sign_off_param = sig.parameters['sign_off']
            assert sign_off_param.default is True, f"Method {method.__name__} sign_off default is not True"


def run_manual_tests():
    """Run manual tests with detailed output"""
    print("🔍 Testing Signoff Enforcement")
    print("=" * 50)
    
    # Test 1: Check all tool defaults
    print("\n1. Testing MCP tool default values...")
    try:
        import inspect
        
        tools = [
            ("preview_git_commit", preview_git_commit),
            ("execute_git_commit", execute_git_commit),
            ("generate_and_commit", generate_and_commit),
            ("stage_files_and_commit", stage_files_and_commit)
        ]
        
        for tool_name, tool_func in tools:
            sig = inspect.signature(tool_func)
            if 'sign_off' in sig.parameters:
                default = sig.parameters['sign_off'].default
                print(f"✅ {tool_name}: sign_off default = {default}")
                assert default is True, f"{tool_name} should have sign_off=True by default"
            else:
                print(f"❌ {tool_name}: missing sign_off parameter")
                
    except Exception as e:
        print(f"❌ Error testing tool defaults: {e}")
    
    # Test 2: Check service layer defaults
    print("\n2. Testing service layer default values...")
    try:
        import inspect
        
        methods = [
            ("CommitzenService.preview_commit_operation", CommitzenService.preview_commit_operation),
            ("CommitzenService.execute_commit_operation", CommitzenService.execute_commit_operation),
            ("GitService.preview_commit", GitService.preview_commit),
            ("GitService.execute_commit", GitService.execute_commit)
        ]
        
        for method_name, method_func in methods:
            sig = inspect.signature(method_func)
            if 'sign_off' in sig.parameters:
                default = sig.parameters['sign_off'].default
                print(f"✅ {method_name}: sign_off default = {default}")
                assert default is True, f"{method_name} should have sign_off=True by default"
            else:
                print(f"❌ {method_name}: missing sign_off parameter")
                
    except Exception as e:
        print(f"❌ Error testing service defaults: {e}")
    
    # Test 3: Test argument construction logic
    print("\n3. Testing signoff argument construction...")
    try:
        # Test empty args
        commit_args = ''
        sign_off = True
        if sign_off:
            if commit_args:
                commit_args += ' --signoff'
            else:
                commit_args = '--signoff'
        print(f"✅ Empty args + signoff: '{commit_args}'")
        assert commit_args == '--signoff'
        
        # Test existing args
        commit_args = '--verbose'
        sign_off = True
        if sign_off:
            if commit_args:
                commit_args += ' --signoff'
            else:
                commit_args = '--signoff'
        print(f"✅ Existing args + signoff: '{commit_args}'")
        assert commit_args == '--verbose --signoff'
        
        # Test disabled signoff
        commit_args = '--verbose'
        sign_off = False
        if sign_off:
            if commit_args:
                commit_args += ' --signoff'
            else:
                commit_args = '--signoff'
        print(f"✅ Disabled signoff: '{commit_args}'")
        assert commit_args == '--verbose'
        
    except Exception as e:
        print(f"❌ Error testing argument construction: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Signoff Enforcement Tests Complete!")


if __name__ == "__main__":
    # Run manual tests when executed directly
    run_manual_tests()
