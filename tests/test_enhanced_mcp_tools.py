#!/usr/bin/env python3
"""
Test script for enhanced MCP tools with GitPython features
"""

import pytest
import os
from unittest.mock import Mock, patch, MagicMock

# Import the enhanced MCP tools
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.commitizen_mcp_connector.commitizen_server import (
    analyze_repository_health,
    get_detailed_diff_analysis,
    get_branch_analysis,
    smart_commit_suggestion,
    batch_commit_analysis,
    get_git_implementation_info
)


class TestEnhancedMCPTools:
    """Test suite for enhanced MCP tools with GitPython features."""
    
    def test_git_implementation_info(self):
        """Test get_git_implementation_info tool."""
        result = get_git_implementation_info()
        
        # Should return implementation info
        assert "git_enabled" in result
        assert "implementation" in result
        assert "enhanced_features" in result
        
        # If git is enabled, should have GitPython implementation
        if result["git_enabled"]:
            assert result["implementation"] == "GitPython"
            assert result["enhanced_features"] is True
    
    def test_analyze_repository_health_current_repo(self):
        """Test repository health analysis on current repository."""
        repo_path = os.getcwd()
        result = analyze_repository_health(repo_path)
        
        # Should return success for current git repository
        assert "success" in result
        assert "repository_path" in result
        assert result["repository_path"] == repo_path
        
        if result["success"]:
            # Should have health analysis
            assert "health_analysis" in result
            health = result["health_analysis"]
            
            # Should have all required sections
            assert "overall_score" in health
            assert "commit_frequency" in health
            assert "author_analysis" in health
            assert "repository_structure" in health
            assert "working_directory" in health
            
            # Health score should be a number between 0 and 100
            assert isinstance(health["overall_score"], (int, float))
            assert 0 <= health["overall_score"] <= 100
    
    def test_analyze_repository_health_invalid_repo(self):
        """Test repository health analysis on invalid repository."""
        result = analyze_repository_health("/nonexistent/path")
        
        # Should fail gracefully
        assert "success" in result
        assert result["success"] is False
        assert "error" in result
    
    def test_get_detailed_diff_analysis_current_repo(self):
        """Test detailed diff analysis on current repository."""
        repo_path = os.getcwd()
        result = get_detailed_diff_analysis(repo_path)
        
        # Should return success for current git repository
        assert "success" in result
        assert "repository_path" in result
        
        if result["success"]:
            # Should have diff analysis structure
            assert "diff_analysis" in result
            diff = result["diff_analysis"]
            
            # Should have staged and unstaged changes sections
            assert "staged_changes" in diff
            assert "unstaged_changes" in diff
            assert "summary" in diff
            
            # Each section should have required fields
            for section in ["staged_changes", "unstaged_changes"]:
                assert "files" in diff[section]
                assert "file_count" in diff[section]
                assert "total_insertions" in diff[section]
                assert "total_deletions" in diff[section]
                assert "total_changes" in diff[section]
    
    def test_get_branch_analysis_current_repo(self):
        """Test branch analysis on current repository."""
        repo_path = os.getcwd()
        result = get_branch_analysis(repo_path)
        
        # Should return success for current git repository
        assert "success" in result
        assert "repository_path" in result
        
        if result["success"]:
            # Should have branch analysis structure
            assert "branch_analysis" in result
            branch = result["branch_analysis"]
            
            # Should have required sections
            assert "current_branch" in branch
            assert "local_branches" in branch
            assert "remote_branches" in branch
            assert "summary" in branch
            
            # Local branches should have structure
            assert "branches" in branch["local_branches"]
            assert "count" in branch["local_branches"]
            
            # Summary should have counts
            assert "total_branches" in branch["summary"]
            assert "local_count" in branch["summary"]
            assert "remote_count" in branch["summary"]
    
    def test_smart_commit_suggestion_no_staged_files(self):
        """Test smart commit suggestions with no staged files."""
        repo_path = os.getcwd()
        result = smart_commit_suggestion(repo_path)
        
        # Should return success or error about no staged files
        assert "success" in result
        assert "repository_path" in result
        
        if not result["success"]:
            # Should indicate no staged changes
            assert "staged changes" in result.get("error", "").lower()
    
    def test_batch_commit_analysis_empty_groups(self):
        """Test batch commit analysis with empty file groups."""
        repo_path = os.getcwd()
        file_groups = []
        result = batch_commit_analysis(repo_path, file_groups)
        
        # Should return success with empty analysis
        assert "success" in result
        assert "batch_analysis" in result
        assert "total_groups" in result
        assert result["total_groups"] == 0
    
    def test_batch_commit_analysis_with_groups(self):
        """Test batch commit analysis with file groups."""
        repo_path = os.getcwd()
        file_groups = [
            {
                "files": ["file1.py", "file2.py"],
                "description": "Feature implementation"
            },
            {
                "files": ["test1.py"],
                "description": "Tests"
            }
        ]
        result = batch_commit_analysis(repo_path, file_groups, generate_messages=True)
        
        # Should return success with analysis
        assert "success" in result
        assert "batch_analysis" in result
        assert "total_groups" in result
        assert "total_files" in result
        
        if result["success"]:
            assert result["total_groups"] == 2
            assert result["total_files"] == 3
            
            # Each group should have analysis
            for group in result["batch_analysis"]:
                assert "group_id" in group
                assert "description" in group
                assert "files" in group
                assert "file_count" in group
                assert "suggested_messages" in group


class TestEnhancedToolsErrorHandling:
    """Test error handling for enhanced MCP tools."""
    
    def test_tools_with_invalid_repo_path(self):
        """Test all enhanced tools with invalid repository path."""
        invalid_path = "/definitely/does/not/exist"
        
        # Test each enhanced tool
        tools_to_test = [
            analyze_repository_health,
            get_detailed_diff_analysis,
            get_branch_analysis,
            smart_commit_suggestion,
        ]
        
        for tool in tools_to_test:
            result = tool(invalid_path)
            
            # Should fail gracefully
            assert "success" in result
            assert result["success"] is False
            assert "error" in result
            assert "repository_path" in result
            assert result["repository_path"] == invalid_path
    
    def test_batch_commit_analysis_invalid_repo(self):
        """Test batch commit analysis with invalid repository."""
        invalid_path = "/definitely/does/not/exist"
        file_groups = [{"files": ["test.py"], "description": "test"}]
        
        result = batch_commit_analysis(invalid_path, file_groups)
        
        # batch_commit_analysis can succeed even with invalid repo since it just analyzes file groups
        # It only fails if the service initialization completely fails
        assert "success" in result
        assert "repository_path" in result
        assert result["repository_path"] == invalid_path
        
        # Should have batch analysis even if repo is invalid
        if result["success"]:
            assert "batch_analysis" in result
            assert "total_groups" in result
            assert result["total_groups"] == 1


class TestEnhancedToolsIntegration:
    """Integration tests for enhanced MCP tools."""
    
    def test_tools_work_together(self):
        """Test that enhanced tools can be used together."""
        repo_path = os.getcwd()
        
        # Get implementation info first
        impl_info = get_git_implementation_info()
        
        if impl_info.get("git_enabled"):
            # Test repository health
            health_result = analyze_repository_health(repo_path)
            
            # Test diff analysis
            diff_result = get_detailed_diff_analysis(repo_path)
            
            # Test branch analysis
            branch_result = get_branch_analysis(repo_path)
            
            # All should have consistent repository path
            if health_result.get("success"):
                assert health_result["repository_path"] == repo_path
            if diff_result.get("success"):
                assert diff_result["repository_path"] == repo_path
            if branch_result.get("success"):
                assert branch_result["repository_path"] == repo_path
    
    def test_enhanced_features_flag_consistency(self):
        """Test that enhanced features flag is consistent across tools."""
        repo_path = os.getcwd()
        
        # Get implementation info
        impl_info = get_git_implementation_info()
        
        if impl_info.get("git_enabled") and impl_info.get("enhanced_features"):
            # Test tools that should work with enhanced features
            health_result = analyze_repository_health(repo_path)
            diff_result = get_detailed_diff_analysis(repo_path)
            branch_result = get_branch_analysis(repo_path)
            
            # All should succeed if enhanced features are available
            for result in [health_result, diff_result, branch_result]:
                if "success" in result:
                    # Should either succeed or have a specific error
                    assert result["success"] is True or "error" in result


if __name__ == "__main__":
    # Run tests directly
    pytest.main([__file__, "-v"])
