# Task 3: Add MCP Tools for Git Operations (Minutes 30-45)

## Objective
Add new MCP tools to expose git functionality through the MCP protocol with proper safety mechanisms.

## Implementation

### New MCP Tools
**File**: `src/commitizen_mcp_connector/commitizen_server.py`

```python
@mcp.tool()
def get_git_status() -> Dict[str, Any]:
    """
    Get current git repository status and staged files.
    
    Returns:
        Dict containing:
        - git_enabled: Whether git operations are available
        - staged_files: List of staged file paths
        - staged_count: Number of staged files
        - repository_path: Path to git repository
        - current_branch: Current git branch name
        - repository_status: Additional status information
    """
    # Check if service.git_enabled
    # If not enabled, return error with git_enabled=False
    # Call service.git_service.get_repository_status()
    # Format and return comprehensive status

@mcp.tool()
def preview_git_commit(
    message: str,
    stage_all: bool = False,
    sign_off: bool = False
) -> Dict[str, Any]:
    """
    Preview git commit operation without executing (dry-run mode).
    
    Args:
        message: Commit message to preview
        stage_all: Whether to stage all changes before commit
        sign_off: Whether to add sign-off to commit
        
    Returns:
        Dict containing:
        - message: The commit message
        - is_valid: Whether message passes validation
        - files_to_commit: List of files that would be committed
        - git_command: Git command that would be executed
        - dry_run: Always True for this tool
        - repository_status: Current repository state
    """
    # Check git availability
    # Call service.preview_commit_operation()
    # Return preview without any execution

@mcp.tool()
def execute_git_commit(
    message: str,
    stage_all: bool = False,
    sign_off: bool = False,
    force_execute: bool = False
) -> Dict[str, Any]:
    """
    Execute actual git commit with safety checks and user approval.
    
    SAFETY: Requires force_execute=True to perform actual commit.
    
    Args:
        message: Commit message to use
        stage_all: Whether to stage all changes before commit
        sign_off: Whether to add sign-off to commit
        force_execute: Must be True to execute actual commit (safety flag)
        
    Returns:
        Dict containing:
        - success: Whether commit was successful
        - commit_hash: Hash of created commit (if successful)
        - message: The commit message used
        - output: Git command output
        - error: Error message (if failed)
        - dry_run: False if actually executed, True if preview only
    """
    # Check git availability
    # Call service.execute_commit_operation()
    # Pass force=force_execute for safety
    # Return execution results

@mcp.tool()
def generate_and_commit(
    type: str,
    subject: str,
    body: Optional[str] = None,
    scope: Optional[str] = None,
    breaking: Optional[bool] = False,
    footer: Optional[str] = None,
    stage_all: bool = True,
    sign_off: bool = False,
    preview_only: bool = True
) -> Dict[str, Any]:
    """
    Generate commit message and optionally execute commit in one step.
    
    Combines message generation with git operations for streamlined workflow.
    
    Args:
        type: Commit type (feat, fix, docs, etc.)
        subject: Commit subject/description
        body: Optional detailed description
        scope: Optional scope of changes
        breaking: Whether this is a breaking change
        footer: Optional footer (e.g., issue references)
        stage_all: Whether to stage all changes
        sign_off: Whether to add sign-off
        preview_only: If True, only preview (default for safety)
        
    Returns:
        Dict containing:
        - message: Generated commit message
        - is_valid: Whether message is valid
        - git_preview: Preview of git operation (if preview_only=True)
        - commit_result: Commit execution result (if preview_only=False)
    """
    # Generate message using existing generate_commit_message()
    # If message generation fails, return error
    # If preview_only=True, call preview_git_commit()
    # If preview_only=False, call execute_git_commit() with force=True
    # Return combined results

@mcp.tool()
def stage_files_and_commit(
    files: List[str],
    message: str,
    sign_off: bool = False,
    dry_run: bool = True
) -> Dict[str, Any]:
    """
    Stage specific files and commit with provided message.
    
    Useful for selective commits of specific files.
    
    Args:
        files: List of file paths to stage
        message: Commit message to use
        sign_off: Whether to add sign-off
        dry_run: Preview only (default True for safety)
        
    Returns:
        Dict containing staging and commit results
    """
    # Validate message format
    # Stage specified files using git_service
    # Execute commit with staged files
    # Return combined results
```

### Enhanced Workflow Tools

```python
@mcp.tool()
def commit_workflow_step(
    workflow_data: Dict[str, Any],
    step: str = "generate"
) -> Dict[str, Any]:
    """
    Multi-step commit workflow with state management.
    
    Args:
        workflow_data: Workflow state data
        step: Current step ("generate" | "preview" | "approve" | "execute")
        
    Returns:
        Dict with workflow state and next step information
    """
    # Handle workflow steps:
    # - "generate": Create commit message from parameters
    # - "preview": Show commit preview with git status
    # - "approve": Validate approval and prepare execution
    # - "execute": Perform actual commit with all safety checks
    
@mcp.tool()
def validate_commit_readiness() -> Dict[str, Any]:
    """
    Comprehensive validation of repository readiness for commit.
    
    Returns:
        Dict containing:
        - ready_to_commit: Boolean overall readiness
        - checks: Dict of individual validation checks
        - recommendations: List of actions to take before commit
    """
    # Check repository state
    # Validate git configuration
    # Check for staged files
    # Verify no merge conflicts
    # Return comprehensive readiness assessment
```

## Integration with Existing Tools

### Enhanced Message Generation
```python
# Modify existing generate_commit_message to include git preview
@mcp.tool()
def generate_commit_message(
    type: str,
    subject: str,
    body: Optional[str] = None,
    scope: Optional[str] = None,
    breaking: Optional[bool] = False,
    footer: Optional[str] = None,
    include_git_preview: bool = False
) -> Dict[str, Any]:
    """Enhanced version with optional git preview."""
    # Generate message using existing logic
    # If include_git_preview=True and git_enabled:
    #   Add git preview to response
    # Return enhanced result with optional git context
```

## Safety Mechanisms

### Default Safety Settings
```python
# All git operations default to safe mode:
DEFAULT_SAFETY_CONFIG = {
    "dry_run": True,           # Preview by default
    "force_required": True,    # Require explicit force flag
    "validate_message": True,  # Always validate messages
    "check_repository": True,  # Validate repo state
    "require_staged": False,   # Allow empty commits for testing
}
```

### Error Handling Patterns
```python
def safe_git_operation(operation_func):
    """Decorator for safe git operations with consistent error handling."""
    def wrapper(*args, **kwargs):
        try:
            # Check git availability
            # Validate parameters
            # Execute operation
            # Return standardized response
        except GitOperationError as e:
            return {"error": str(e), "success": False, "type": "git_error"}
        except CommitValidationError as e:
            return {"error": str(e), "success": False, "type": "validation_error"}
        except Exception as e:
            return {"error": str(e), "success": False, "type": "unexpected_error"}
    return wrapper
```

## Usage Flow Examples

### Basic Commit Workflow
```python
# 1. Check repository status
status = get_git_status()

# 2. Generate and preview commit
preview = generate_and_commit(
    type="feat",
    subject="add git commit functionality",
    preview_only=True
)

# 3. AI Assistant shows preview to user
# "This will commit 3 files with message 'feat: add git commit functionality'. Proceed?"

# 4. Execute after user approval
if user_approves:
    result = execute_git_commit(
        message=preview["message"],
        stage_all=True,
        force_execute=True
    )
```

### Selective File Commit
```python
# 1. Stage specific files and commit
result = stage_files_and_commit(
    files=["src/new_feature.py", "tests/test_new_feature.py"],
    message="feat: implement new feature with tests",
    dry_run=False  # Execute after user approval
)
```

## Success Criteria
- [ ] All MCP tools properly registered and accessible
- [ ] Safety mechanisms prevent accidental commits
- [ ] Git operations integrate seamlessly with existing message tools
- [ ] Error handling provides clear feedback
- [ ] Workflow tools support multi-step approval process

## Next Steps
Proceed to Task 4: Testing and Validation of git integration.
