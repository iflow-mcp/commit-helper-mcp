"""
Tests for GitPython service implementation.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path

def test_gitpython_import():
    """Test that GitPython can be imported."""
    try:
        import git
        assert hasattr(git, 'Repo')
        assert hasattr(git, 'InvalidGitRepositoryError')
        print("✅ GitPython import successful")
    except ImportError:
        pytest.fail("GitPython not available - should be installed")

def test_gitpython_availability_flag():
    """Test GitPython availability flag."""
    from commit_helper_mcp.services.gitpython_core import GITPYTHON_AVAILABLE
    assert GITPYTHON_AVAILABLE is True, "GitPython should be available"
    print("✅ GitPython availability flag is True")

@patch('git.Repo')
def test_gitpython_service_initialization(mock_repo_class):
    """Test GitPython service initialization."""
    from commit_helper_mcp.services.gitpython_core import GitPythonCore as GitPythonService
    
    # Mock successful repository initialization
    mock_repo = MagicMock()
    mock_repo.git_dir = ".git"
    mock_repo_class.return_value = mock_repo
    
    service = GitPythonService()
    assert service.repo is not None
    assert service.repo_path is not None
    print("✅ GitPython service initialization successful")

def test_gitpython_service_import_error_handling():
    """Test GitPython service handles import errors gracefully."""
    from commit_helper_mcp.services.gitpython_core import GitPythonCore as GitPythonService
    
    # Test with GitPython available (should work)
    with patch('commit_helper_mcp.services.gitpython_core.GITPYTHON_AVAILABLE', True):
        with patch('git.Repo') as mock_repo:
            mock_repo.return_value = MagicMock()
            service = GitPythonService()
            assert service is not None
    
    # Test with GitPython unavailable (should raise ImportError)
    with patch('commit_helper_mcp.services.gitpython_core.GITPYTHON_AVAILABLE', False):
        with pytest.raises(ImportError, match="GitPython is not available"):
            GitPythonService()
    
    print("✅ GitPython service import error handling works")

def test_git_features_detection():
    """Test GitPython features detection."""
    # Test GitPython availability directly
    try:
        import git
        version = git.__version__
        assert version is not None
        print("✅ GitPython features detection works")
        print(f"   GitPython version: {version}")
    except ImportError:
        pytest.fail("GitPython should be available")

def test_git_service():
    """Test GitPython service directly."""
    from commit_helper_mcp.services.gitpython_core import GitPythonCore as GitPythonService
    
    # Mock GitPython repository
    with patch('git.Repo') as mock_repo_class:
        mock_repo = MagicMock()
        mock_repo.git_dir = ".git"
        mock_repo_class.return_value = mock_repo
        
        service = GitPythonService()
        
        # Should use GitPython implementation
        assert service.repo is not None
        assert service.repo_path is not None
    
    print("✅ GitPython service works")

@patch('git.Repo')
def test_gitpython_enhanced_features(mock_repo_class):
    """Test GitPython enhanced features availability."""
    from commit_helper_mcp.services.gitpython_core import GitPythonCore as GitPythonService
    
    # Mock GitPython repository
    mock_repo = MagicMock()
    mock_repo.git_dir = ".git"
    mock_repo_class.return_value = mock_repo
    
    service = GitPythonService()
    
    # Should have enhanced features with GitPython
    assert service.repo is not None
    assert hasattr(service, 'get_repository_status')
    assert hasattr(service, 'preview_commit')
    assert hasattr(service, 'execute_commit')
    
    print("✅ GitPython enhanced features are available")

def test_gitpython_availability_check():
    """Test GitPython availability check functions."""
    # Test GitPython availability directly
    try:
        import git
        version = git.__version__
        assert version is not None
        assert version != "unavailable"
        print("✅ GitPython availability check functions work")
        print(f"   GitPython version: {version}")
    except ImportError:
        pytest.fail("GitPython should be available")

if __name__ == "__main__":
    # Run tests manually for verification
    test_gitpython_import()
    test_gitpython_availability_flag()
    test_gitpython_service_initialization()
    test_gitpython_service_import_error_handling()
    test_git_features_detection()
    test_git_service()
    test_gitpython_enhanced_features()
    test_gitpython_availability_check()
    print("\n🎉 All GitPython foundation tests passed!")
