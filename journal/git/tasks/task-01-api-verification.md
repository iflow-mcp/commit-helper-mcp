# Task 1: API Verification and Foundation (Minutes 0-15)

## Objective
Verify the actual availability of Commitizen's git APIs and establish the foundation for git integration based on what's actually available.

## Implementation Steps

### Step 1: Create API Verification Script
**File**: `tests/verify_commitizen_git_apis.py`

```python
def test_commitizen_imports() -> Dict[str, Any]:
    """
    Test which Commitizen APIs are actually available.
    
    Returns:
        Dict with categories: basic_apis, git_apis, command_apis, exception_apis
        Each category maps API names to boolean availability
    """
    # Test basic APIs (known to work): factory, BaseConfig, CommitizenException
    # Test git APIs (questionable): GitCommit, is_git_project, get_staged_files_remotes
    # Test command APIs: Commit class
    # Test git exceptions: GitCommandError, NoStagedFilesError, NotAGitProjectError

def determine_implementation_strategy(results: Dict[str, Any]) -> str:
    """
    Determine implementation strategy based on API availability.
    
    Returns:
        "commitizen_native" | "commitizen_git_only" | "subprocess_fallback"
    """
    # If git APIs + command APIs available -> commitizen_native
    # If only git APIs available -> commitizen_git_only  
    # If no git APIs available -> subprocess_fallback
```

### Step 2: Design Implementation Strategies

#### Strategy A: Commitizen Native APIs
```python
class GitService:
    """Use Commitizen's internal git APIs directly."""
    
    def __init__(self, repo_path: Optional[str] = None):
        # Initialize with commitizen.git.GitCommit
        # Use commitizen.git.is_git_project for validation
    
    def get_staged_files(self) -> List[str]:
        # Use commitizen.git.get_staged_files_remotes()
    
    def execute_commit(self, message: str, **kwargs) -> Dict[str, Any]:
        # Use GitCommit.commit() method
```

#### Strategy B: Subprocess Fallback
```python
class GitService:
    """Use subprocess calls to git commands."""
    
    def __init__(self, repo_path: Optional[str] = None):
        # Validate git repo with: subprocess.run(["git", "rev-parse", "--git-dir"])
    
    def get_staged_files(self) -> List[str]:
        # Use: subprocess.run(["git", "diff", "--cached", "--name-only"])
    
    def execute_commit(self, message: str, **kwargs) -> Dict[str, Any]:
        # Use: subprocess.run(["git", "commit", "-m", message])
```

## Success Criteria
- [ ] Verification script determines API availability
- [ ] Implementation strategy chosen based on results
- [ ] Foundation class structure defined

## Next Steps
Based on verification results, proceed to appropriate implementation task.
