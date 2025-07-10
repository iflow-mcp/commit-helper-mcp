"""
GitPython Service Wrapper

Provides a simplified interface to GitPython functionality.
"""

import logging
from typing import Dict, Any, List, Optional, Union
from pathlib import Path

logger = logging.getLogger(__name__)

class GitService:
    """
    GitPython-based git service.
    
    This is the primary git service that uses GitPython for all operations.
    """
    
    def __init__(self, repo_path: Optional[Union[str, Path]] = None):
        """
        Initialize GitPython service.
        
        Args:
            repo_path: Path to git repository
        """
        self.repo_path = Path(repo_path) if repo_path else Path.cwd()
        self.implementation_type = "GitPython"
        
        # Initialize GitPython service
        try:
            from .gitpython_service import GitPythonService, GITPYTHON_AVAILABLE
            if not GITPYTHON_AVAILABLE:
                raise RuntimeError("GitPython is not available. Install with: pip install GitPython>=3.1.40")
            
            self.implementation = GitPythonService(self.repo_path)
            logger.info("GitPython service initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize GitPython service: {e}")
            raise RuntimeError(f"GitPython service initialization failed: {e}")
    
    # Direct interface methods
    def get_repository_status(self) -> Dict[str, Any]:
        """Get repository status using GitPython."""
        status = self.implementation.get_repository_status()
        status["implementation"] = self.implementation_type
        return status
    
    def preview_commit(self, message: str, **kwargs) -> Dict[str, Any]:
        """Preview commit using GitPython."""
        preview = self.implementation.preview_commit(message, **kwargs)
        preview["implementation"] = self.implementation_type
        return preview
    
    def execute_commit(self, message: str, force_execute: bool = False, **kwargs) -> Dict[str, Any]:
        """Execute commit using GitPython."""
        result = self.implementation.execute_commit(message, force_execute=force_execute, **kwargs)
        result["implementation"] = self.implementation_type
        return result
    
    @property
    def enhanced_features_available(self) -> bool:
        """Check if enhanced features are available (always True for GitPython)."""
        return True
    
    def get_enhanced_status(self) -> Dict[str, Any]:
        """Get enhanced status using GitPython."""
        return self.implementation.get_repository_status()
    
    def add_files(self, *files: str, force_execute: bool = False) -> Dict[str, Any]:
        """Add files using GitPython."""
        result = self.implementation.add_files(*files, force_execute=force_execute)
        result["implementation"] = self.implementation_type
        return result
    
    def get_commits(self, max_count: int = 10, since: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get commit history using GitPython."""
        if hasattr(self.implementation, 'get_commits'):
            return self.implementation.get_commits(max_count, since)
        else:
            logger.warning("get_commits not implemented in GitPython service")
            return []

# Alias for backward compatibility
GitCompatibilityService = GitService
