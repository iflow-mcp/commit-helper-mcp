#!/usr/bin/env python3
"""
Test suite for git MCP tools

Tests the new git-related MCP tools added in Task 3.
"""

import sys
import os
import pytest
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from commitizen_mcp_connector.commitizen_server import (
    get_git_status,
    preview_git_commit,
    execute_git_commit,
    generate_and_commit,
    validate_commit_readiness,
    stage_files_and_commit,
    commit_workflow_step,
    generate_commit_message
)


class TestGitMCPTools:
    """Test class for git MCP tools"""
    
    def test_get_git_status(self):
        """Test get_git_status tool"""
        status = get_git_status(".")
        
        # Should always return a dict with git_enabled field
        assert isinstance(status, dict)
        assert 'git_enabled' in status
        
        if status['git_enabled']:
            # If git is enabled, should have repository info
            assert 'repository_path' in status
            assert 'staged_files' in status
            assert 'staged_count' in status
            assert isinstance(status['staged_files'], list)
            assert isinstance(status['staged_count'], int)
        else:
            # If git is disabled, should have error message
            assert 'error' in status
    
    def test_validate_commit_readiness(self):
        """Test validate_commit_readiness tool"""
        readiness = validate_commit_readiness(".")
        
        # Should always return a dict with required fields
        assert isinstance(readiness, dict)
        assert 'ready_to_commit' in readiness
        assert 'git_enabled' in readiness
        assert isinstance(readiness['ready_to_commit'], bool)
        assert isinstance(readiness['git_enabled'], bool)
        
        if readiness['git_enabled']:
            # If git is enabled, should have checks and recommendations
            assert 'checks' in readiness
            assert 'recommendations' in readiness
            assert isinstance(readiness['checks'], dict)
            assert isinstance(readiness['recommendations'], list)
        else:
            # If git is disabled, should have error message
            assert 'error' in readiness
    
    def test_preview_git_commit(self):
        """Test preview_git_commit tool"""
        test_message = "feat: add git MCP tools for repository operations"
        preview = preview_git_commit(test_message, ".")
        
        # Should always return a dict with required fields
        assert isinstance(preview, dict)
        assert 'git_enabled' in preview
        assert 'message' in preview
        assert 'dry_run' in preview
        assert preview['message'] == test_message
        assert preview['dry_run'] is True  # Preview is always dry run
        
        if preview['git_enabled']:
            # If git is enabled, should have validation and file info
            assert 'is_valid' in preview
            assert 'files_to_commit' in preview
            assert 'staged_files_count' in preview
            assert isinstance(preview['is_valid'], bool)
            assert isinstance(preview['files_to_commit'], list)
            assert isinstance(preview['staged_files_count'], int)
        else:
            # If git is disabled, should have error message
            assert 'error' in preview
    
    def test_execute_git_commit_safety(self):
        """Test execute_git_commit safety mechanisms"""
        test_message = "test: verify safety mechanisms work"
        
        # Test without force flag - should not execute
        result = execute_git_commit(test_message, ".", force_execute=False)
        
        assert isinstance(result, dict)
        assert 'executed' in result
        assert 'dry_run' in result
        assert result['executed'] is False
        assert result['dry_run'] is True
        assert 'error' in result
        assert 'force_execute=True required' in result['error']
    
    def test_generate_and_commit_preview(self):
        """Test generate_and_commit in preview mode"""
        result = generate_and_commit(
            type="feat",
            subject="add comprehensive git integration",
            repo_path=".",
            body="Implements git status, preview, and commit functionality with safety checks",
            preview_only=True
        )
        
        # Should always return a dict with required fields
        assert isinstance(result, dict)
        assert 'preview_only' in result
        assert result['preview_only'] is True
        
        # Should have message generation results
        assert 'message' in result
        assert 'is_valid' in result
        
        if result.get('message'):
            # If message was generated successfully
            assert isinstance(result['message'], str)
            assert len(result['message']) > 0
            assert isinstance(result['is_valid'], bool)
        else:
            # If message generation failed
            assert 'error' in result


def run_manual_tests():
    """Run manual tests with detailed output"""
    print("🔍 Testing Git MCP Tools")
    print("=" * 50)
    
    # Test 1: Get git status
    print("\n1. Testing get_git_status()...")
    try:
        status = get_git_status()
        print(f"✅ Git enabled: {status.get('git_enabled', False)}")
        print(f"📁 Repository path: {status.get('repository_path', 'N/A')}")
        print(f"📋 Staged files: {status.get('staged_count', 0)} files")
        if status.get('staged_files'):
            for file in status['staged_files']:
                print(f"   - {file}")
        if status.get('error'):
            print(f"⚠️  Error: {status['error']}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 2: Validate commit readiness
    print("\n2. Testing validate_commit_readiness()...")
    try:
        readiness = validate_commit_readiness()
        print(f"✅ Ready to commit: {readiness.get('ready_to_commit', False)}")
        print(f"🔧 Git enabled: {readiness.get('git_enabled', False)}")
        
        checks = readiness.get('checks', {})
        for check, result in checks.items():
            print(f"   {check}: {'✅' if result else '❌'} {result}")
        
        recommendations = readiness.get('recommendations', [])
        if recommendations:
            print("💡 Recommendations:")
            for rec in recommendations:
                print(f"   - {rec}")
        
        if readiness.get('error'):
            print(f"⚠️  Error: {readiness['error']}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 3: Preview commit (with a test message)
    print("\n3. Testing preview_git_commit()...")
    try:
        test_message = "feat: add git MCP tools for repository operations"
        preview = preview_git_commit(test_message)
        print(f"✅ Git enabled: {preview.get('git_enabled', False)}")
        print(f"📝 Message valid: {preview.get('is_valid', False)}")
        print(f"📁 Files to commit: {preview.get('staged_files_count', 0)}")
        print(f"🔍 Dry run: {preview.get('dry_run', True)}")
        
        if preview.get('files_to_commit'):
            print("Files that would be committed:")
            for file in preview['files_to_commit']:
                print(f"   - {file}")
        
        if preview.get('error'):
            print(f"⚠️  Error: {preview['error']}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 4: Generate and commit (preview only)
    print("\n4. Testing generate_and_commit() in preview mode...")
    try:
        result = generate_and_commit(
            type="feat",
            subject="add comprehensive git integration",
            body="Implements git status, preview, and commit functionality with safety checks",
            preview_only=True
        )
        print(f"✅ Message generated: {result.get('message') is not None}")
        print(f"📝 Message valid: {result.get('is_valid', False)}")
        print(f"🔍 Preview only: {result.get('preview_only', True)}")
        print(f"🔧 Git enabled: {result.get('git_enabled', False)}")
        
        if result.get('message'):
            print(f"Generated message: {result['message']}")
        
        if result.get('error'):
            print(f"⚠️  Error: {result['error']}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 5: Test safety mechanism - execute without force flag
    print("\n5. Testing safety mechanism (execute_git_commit without force)...")
    try:
        test_message = "test: verify safety mechanisms work"
        result = execute_git_commit(test_message, force_execute=False)
        print(f"✅ Safety check: {result.get('executed', True) == False}")
        print(f"🔒 Force required: {'force_execute=True required' in result.get('error', '')}")
        print(f"🔍 Dry run: {result.get('dry_run', False)}")
        
        if result.get('error'):
            print(f"⚠️  Expected safety error: {result['error']}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Git MCP Tools Test Complete!")


if __name__ == "__main__":
    # Run manual tests when executed directly
    run_manual_tests()
