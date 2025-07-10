"""
Git Service for Commitizen MCP Connector

Provides git operations using Commitizen's native git APIs with safety-first approach.
All operations default to preview mode with explicit force flags required for execution.
"""

import logging
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
import os
import subprocess
import re

# Commitizen git APIs (verified as available)
from commitizen.git import (
    is_git_project, 
    is_staging_clean, 
    commit, 
    add,
    get_commits,
    GitCommit
)
from commitizen.exceptions import (
    GitCommandError, 
    NotAGitProjectError, 
    CommitizenException
)
from commitizen.config import BaseConfig

logger = logging.getLogger(__name__)


# Security functions for local usage
def sanitize_commit_message(message: str) -> str:
    """
    Basic sanitization for commit messages in local usage.
    
    Args:
        message: Raw commit message
        
    Returns:
        Sanitized commit message
        
    Raises:
        ValueError: If message is invalid or too long
    """
    if not message or not message.strip():
        raise ValueError("Commit message cannot be empty")
    
    # Remove dangerous shell metacharacters for local security
    dangerous_chars = ['`', '$', ';', '|', '&', '>', '<', '\x00']
    sanitized = message
    for char in dangerous_chars:
        sanitized = sanitized.replace(char, '')
    
    # Basic length limit for local usage
    if len(sanitized) > 1000:
        raise ValueError("Commit message too long (max 1000 characters)")
    
    # Remove excessive whitespace
    sanitized = re.sub(r'\s+', ' ', sanitized.strip())
    
    if not sanitized:
        raise ValueError("Commit message becomes empty after sanitization")
    
    return sanitized


def validate_file_path(file_path: str, repo_root: Path) -> str:
    """
    Basic path validation for local usage.
    
    Args:
        file_path: File path to validate
        repo_root: Repository root path
        
    Returns:
        Validated file path
        
    Raises:
        ValueError: If path is invalid or outside repository
    """
    if not file_path or not file_path.strip():
        raise ValueError("File path cannot be empty")
    
    try:
        # Resolve path and ensure it's within repository
        full_path = (repo_root / file_path).resolve()
        repo_root_resolved = repo_root.resolve()
        
        # Check if path is within repository bounds
        if not str(full_path).startswith(str(repo_root_resolved)):
            raise ValueError(f"File path outside repository: {file_path}")
        
        return file_path.strip()
    except Exception as e:
        raise ValueError(f"Invalid file path '{file_path}': {e}")


class GitOperationError(Exception):
    """Custom exception for git operation failures."""
    pass


class CommitValidationError(Exception):
    """Custom exception for commit validation failures."""
    pass


class GitService:
    """
    Git operations service using Commitizen's native git APIs.
    
    Implements safety-first approach:
    - All operations default to preview/dry-run mode
    - Actual execution requires explicit force flags
    - Repository validation before all operations
    - Comprehensive error handling
    """
    
    def __init__(self, repo_path: Optional[Union[str, Path]] = None):
        """
        Initialize GitService with repository validation.
        
        Args:
            repo_path: Path to git repository (defaults to current directory)
            
        Raises:
            NotAGitProjectError: If path is not a git repository
        """
        self.repo_path = Path(repo_path) if repo_path else Path.cwd()
        self._config: Optional[BaseConfig] = None
        
        # Validate repository
        self._validate_repository()
        
        logger.info(f"GitService initialized for repository: {self.repo_path}")
    
    def _validate_repository(self) -> None:
        """
        Validate that the current path is a git repository.
        
        Raises:
            NotAGitProjectError: If not a git repository
        """
        original_cwd = None
        try:
            # Change to repository directory for validation
            original_cwd = os.getcwd()
            os.chdir(self.repo_path)
            
            if not is_git_project():
                raise NotAGitProjectError(f"Not a git repository: {self.repo_path}")
                
        except Exception as e:
            if isinstance(e, NotAGitProjectError):
                raise
            raise NotAGitProjectError(f"Repository validation failed: {e}")
        finally:
            # Restore original directory if it was set
            if original_cwd is not None:
                os.chdir(original_cwd)
    
    def _get_config(self) -> BaseConfig:
        """
        Get or create BaseConfig instance.
        
        Returns:
            BaseConfig instance for repository operations
        """
        if self._config is None:
            try:
                # Initialize with repository context
                original_cwd = os.getcwd()
                os.chdir(self.repo_path)
                
                self._config = BaseConfig()
                
            except Exception as e:
                logger.error(f"Failed to create BaseConfig: {e}")
                raise CommitizenException(f"Configuration initialization failed: {e}")
            finally:
                # Restore original directory
                os.chdir(original_cwd)
        
        return self._config
    
    def get_repository_status(self) -> Dict[str, Any]:
        """
        Get current repository status including staging area.
        
        Returns:
            Dict containing repository status information
        """
        try:
            original_cwd = os.getcwd()
            os.chdir(self.repo_path)
            
            # Check if staging area is clean
            staging_clean = is_staging_clean()
            
            # Get staged files using git command (since Commitizen doesn't expose this directly)
            staged_files = []
            try:
                result = subprocess.run(
                    ["git", "diff", "--cached", "--name-only"],
                    capture_output=True, text=True, timeout=10
                )
                if result.returncode == 0:
                    staged_files = [f.strip() for f in result.stdout.split('\n') if f.strip()]
            except (subprocess.TimeoutExpired, FileNotFoundError) as e:
                logger.warning(f"Could not get staged files: {e}")
            
            # Get recent commits for context
            recent_commits = []
            try:
                commits = get_commits()[:5]  # Get last 5 commits
                for commit_obj in commits:
                    if hasattr(commit_obj, 'rev') and hasattr(commit_obj, 'title'):
                        recent_commits.append({
                            "rev": commit_obj.rev,
                            "title": commit_obj.title,
                            "body": getattr(commit_obj, 'body', ''),
                            "author": getattr(commit_obj, 'author', '')
                        })
            except Exception as e:
                logger.warning(f"Could not get recent commits: {e}")
            
            return {
                "repository_path": str(self.repo_path),
                "is_git_repository": True,
                "staging_clean": staging_clean,
                "staged_files": staged_files,
                "staged_files_count": len(staged_files),
                "recent_commits": recent_commits
            }
            
        except Exception as e:
            logger.error(f"Failed to get repository status: {e}")
            raise GitCommandError(f"Repository status check failed: {e}")
        finally:
            os.chdir(original_cwd)
    
    def preview_commit(self, message: str, sign_off: bool = True, **kwargs) -> Dict[str, Any]:
        """
        Preview a commit operation without executing it.
        
        Args:
            message: Commit message
            sign_off: Whether to add sign-off to commit (default: True)
            **kwargs: Additional commit options (author, committer_date, etc.)
            
        Returns:
            Dict containing preview information
        """
        try:
            original_cwd = os.getcwd()
            os.chdir(self.repo_path)
            
            # Get current status
            status = self.get_repository_status()
            
            if status["staging_clean"]:
                return {
                    "success": False,
                    "error": "No staged changes to commit",
                    "staged_files": [],
                    "message": message,
                    "would_execute": False
                }
            
            # Prepare commit preview
            preview = {
                "success": True,
                "message": message,
                "staged_files": status["staged_files"],
                "staged_files_count": status["staged_files_count"],
                "would_execute": True,
                "commit_options": kwargs,
                "repository_path": str(self.repo_path)
            }
            
            return preview
            
        except Exception as e:
            logger.error(f"Commit preview failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "message": message,
                "would_execute": False
            }
        finally:
            os.chdir(original_cwd)
    
    def execute_commit(self, message: str, force_execute: bool = False, sign_off: bool = True, **kwargs) -> Dict[str, Any]:
        """
        Execute a commit operation with safety checks and security validation.
        
        Args:
            message: Commit message
            force_execute: Must be True to actually execute the commit
            sign_off: Whether to add sign-off to commit (default: True)
            **kwargs: Additional commit options (committer_date, etc.)
            
        Returns:
            Dict containing execution results
        """
        if not force_execute:
            return {
                "success": False,
                "error": "force_execute=True required for actual commit execution",
                "message": message,
                "executed": False,
                "preview": self.preview_commit(message, **kwargs)
            }
        
        # Security: Sanitize commit message for local usage
        try:
            sanitized_message = sanitize_commit_message(message)
            logger.debug(f"Sanitized commit message: {sanitized_message}")
        except ValueError as e:
            return {
                "success": False,
                "error": f"Invalid commit message: {e}",
                "message": message,
                "executed": False
            }
        
        original_cwd = os.getcwd()
        try:
            os.chdir(self.repo_path)
            
            # First check if there's anything to commit
            if is_staging_clean():
                return {
                    "success": False,
                    "error": "No staged changes to commit",
                    "message": sanitized_message,
                    "executed": False
                }
            
            # Execute the commit using Commitizen's commit function
            commit_args = kwargs.get('args', '')
            
            # Add signoff flag if requested
            if sign_off:
                if commit_args:
                    commit_args += ' --signoff'
                else:
                    commit_args = '--signoff'
            
            committer_date = kwargs.get('committer_date', None)
            
            # Debug logging
            logger.info(f"Executing commit with args: '{commit_args}', sign_off: {sign_off}")
            logger.info(f"Message: '{sanitized_message}'")
            
            # The commit function returns a Command object that's already executed
            commit_command = commit(sanitized_message, commit_args, committer_date)
            
            # Check if the command succeeded
            if commit_command.return_code == 0:
                return {
                    "success": True,
                    "message": sanitized_message,
                    "original_message": message,
                    "executed": True,
                    "command_result": {
                        "return_code": commit_command.return_code,
                        "stdout": commit_command.out,
                        "stderr": commit_command.err
                    },
                    "repository_path": str(self.repo_path)
                }
            else:
                return {
                    "success": False,
                    "error": f"Git commit failed with return code {commit_command.return_code}: {commit_command.err}",
                    "message": sanitized_message,
                    "executed": False,
                    "command_result": {
                        "return_code": commit_command.return_code,
                        "stdout": commit_command.out,
                        "stderr": commit_command.err
                    }
                }
            
        except GitCommandError as e:
            logger.error(f"Git commit failed: {e}")
            return {
                "success": False,
                "error": f"Git commit failed: {e}",
                "message": message,
                "executed": False
            }
        except Exception as e:
            logger.error(f"Commit execution failed: {e}")
            return {
                "success": False,
                "error": f"Commit execution failed: {e}",
                "message": message,
                "executed": False
            }
        finally:
            os.chdir(original_cwd)
    
    def add_files(self, *files: str, force_execute: bool = False) -> Dict[str, Any]:
        """
        Add files to staging area with path validation.
        
        Args:
            *files: Files to add to staging
            force_execute: Must be True to actually execute the add
            
        Returns:
            Dict containing execution results
        """
        if not force_execute:
            return {
                "success": False,
                "error": "force_execute=True required for actual file staging",
                "files": list(files),
                "executed": False
            }
        
        try:
            # Security: Validate file paths for local usage
            validated_files = []
            for file_path in files:
                try:
                    validated_path = validate_file_path(file_path, self.repo_path)
                    validated_files.append(validated_path)
                except ValueError as e:
                    return {
                        "success": False,
                        "error": f"Invalid file path '{file_path}': {e}",
                        "files": list(files),
                        "executed": False
                    }
            
            original_cwd = os.getcwd()
            os.chdir(self.repo_path)
            
            # Execute the add using Commitizen's add function with validated files
            add_command = add(*validated_files)
            
            # Check if the command succeeded
            if add_command.return_code == 0:
                return {
                    "success": True,
                    "files": validated_files,
                    "original_files": list(files),
                    "executed": True,
                    "command_result": {
                        "return_code": add_command.return_code,
                        "stdout": add_command.out,
                        "stderr": add_command.err
                    },
                    "repository_path": str(self.repo_path)
                }
            else:
                return {
                    "success": False,
                    "error": f"Git add failed with return code {add_command.return_code}: {add_command.err}",
                    "files": validated_files,
                    "executed": False,
                    "command_result": {
                        "return_code": add_command.return_code,
                        "stdout": add_command.out,
                        "stderr": add_command.err
                    }
                }
            
        except GitCommandError as e:
            logger.error(f"Git add failed: {e}")
            return {
                "success": False,
                "error": f"Git add failed: {e}",
                "files": list(files),
                "executed": False
            }
        except Exception as e:
            logger.error(f"Add execution failed: {e}")
            return {
                "success": False,
                "error": f"Add execution failed: {e}",
                "files": list(files),
                "executed": False
            }
        finally:
            os.chdir(original_cwd)
