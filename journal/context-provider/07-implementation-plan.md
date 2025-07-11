# Implementation Plan: Global Context Provider

## Overview

This document outlines the implementation plan for adding the Global Context Provider to the Commit Helper MCP. The implementation will be done in phases to ensure backward compatibility and thorough testing.

## Phase 1: Create Context Provider Module

### 1.1 Create Base Thread-Local Singleton

**File**: `src/commit_helper_mcp/context/thread_local.py`

```python
import threading
from typing import Dict, Any, Optional, TypeVar, Generic, Type

T = TypeVar('T')

class ThreadLocalSingleton(Generic[T]):
    """Base class for thread-local singletons."""
    # Implementation as designed
```

### 1.2 Create Repository Context

**File**: `src/commit_helper_mcp/context/models.py`

```python
from dataclasses import dataclass, field
from typing import Dict, Any, Optional

@dataclass
class RepositoryContext:
    """Repository context information."""
    # Implementation as designed
```

### 1.3 Create Global Context Provider

**File**: `src/commit_helper_mcp/context/provider.py`

```python
from .thread_local import ThreadLocalSingleton
from .models import RepositoryContext

class TestableGlobalContextProvider(ThreadLocalSingleton["TestableGlobalContextProvider"]):
    """Thread-local singleton provider for global repository context."""
    # Implementation as designed

# Global instance and convenience functions
context_provider = TestableGlobalContextProvider()
```

## Phase 2: Update Repository Manager

### 2.1 Integrate Context Provider

**File**: `src/commit_helper_mcp/services/repository_manager.py`

Update the `resolve_repository_path` method to use the context provider:

```python
from ..context.provider import context_provider

def resolve_repository_path(self, repo_path: Optional[str] = None) -> str:
    """
    Resolve repository path with priority order.
    
    Priority:
    1. Explicit repo_path parameter
    2. Global context provider
    3. Settings default_repo_path
    4. Current working directory
    """
    # Implementation as designed
```

## Phase 3: Update MCP Server

### 3.1 Add Client Connection Handler

**File**: `src/commit_helper_mcp/server/base_server.py`

```python
from ..context.provider import context_provider

@mcp.on_connect
def handle_connect(client_info):
    """Handle client connection and update context."""
    context_provider.set_client_info(client_info)
    logger.info(f"Client connected: {client_info.get('client_id', 'unknown')}")
```

## Phase 4: Update Tool Definitions

### 4.1 Make Repository Parameters Optional

Update all git-related tools to make `repo_path` optional:

**Files to Update**:
- `src/commit_helper_mcp/server/git_tools.py`
- `src/commit_helper_mcp/server/enhanced_tools.py`

Example update:

```python
from ..context.provider import get_repository_path, validate_git_for_operation

@mcp.tool()
def get_enhanced_git_status(repo_path: Optional[str] = None) -> Dict[str, Any]:
    """Get enhanced git repository status."""
    if repo_path is None:
        is_valid, error_response = validate_git_for_operation()
        if not is_valid:
            return error_response
        repo_path = get_repository_path()
    # Rest of implementation
```

## Phase 5: Create Tests

### 5.1 Unit Tests

**File**: `tests/unit/context/test_context_provider.py`

```python
import pytest
from src.commit_helper_mcp.context.provider import TestableGlobalContextProvider

class TestRepositoryContext:
    """Tests for RepositoryContext data class."""
    # Test implementations

class TestGlobalContextProvider:
    """Tests for GlobalContextProvider."""
    # Test implementations
    
    def test_validate_repository_no_access(self, mock_access):
        """Test repository validation with no read access."""
        mock_access.return_value = False
        provider = TestableGlobalContextProvider()
        provider._validate_repository("/restricted/path")
        
        assert provider._context.is_valid is False
        assert "No read access" in provider._context.validation_error
```

### 5.2 Integration Tests

**File**: `tests/integration/context/test_tool_integration.py`

```python
class TestContextProviderWithTools:
    """Integration tests for context provider with MCP tools."""
    # Test implementations
```

### 5.3 End-to-End Tests

**File**: `tests/end_to_end/context/test_real_repositories.py`

```python
class TestContextProviderE2E:
    """End-to-end tests for context provider with real repositories."""
    # Test implementations
```

## Phase 6: Update Documentation

### 6.1 Update README

Add section about automatic repository detection:

```markdown
## Automatic Repository Detection

The Commit Helper MCP automatically detects your repository context, eliminating the need to specify repository paths for each operation.

### Detection Priority
1. Explicit repository path (if provided)
2. MCP client context
3. COMMITIZEN_REPO_PATH environment variable
4. Current working directory
```

### 6.2 Update Tool Documentation

Update all tool documentation to indicate that `repo_path` is optional.

## Implementation Timeline

### Week 1: Foundation
- [ ] Create context provider module structure
- [ ] Implement ThreadLocalSingleton base class
- [ ] Implement RepositoryContext model
- [ ] Implement TestableGlobalContextProvider

### Week 2: Integration
- [ ] Update RepositoryManager
- [ ] Update MCP server with connection handler
- [ ] Update tool definitions (make repo_path optional)
- [ ] Test basic functionality

### Week 3: Testing
- [ ] Create unit tests
- [ ] Create integration tests
- [ ] Create end-to-end tests
- [ ] Fix any issues found during testing

### Week 4: Documentation and Polish
- [ ] Update README
- [ ] Update tool documentation
- [ ] Create migration guide
- [ ] Performance testing and optimization

## Migration Guide

### For Users

No changes required! The update is backward compatible:
- Existing code with explicit `repo_path` continues to work
- New code can omit `repo_path` for automatic detection

### For Developers

To use the context provider in new tools:

```python
from ..context.provider import get_repository_path, validate_repository_for_operation

@mcp.tool()
def new_tool(repo_path: Optional[str] = None) -> Dict[str, Any]:
    """New tool with optional repository path."""
    if repo_path is None:
        is_valid, error_response = validate_repository_for_operation()
        if not is_valid:
            return error_response
        repo_path = get_repository_path()
    # Tool implementation
```

## Testing Strategy

### Unit Test Coverage
- Context provider initialization
- Repository detection logic
- Validation methods
- Thread isolation

### Integration Test Coverage
- Tool integration
- Service integration
- Error propagation

### End-to-End Test Coverage
- Real repository operations
- Error scenarios
- Performance benchmarks

## Risk Mitigation

### Backward Compatibility
- All changes are additive
- Existing interfaces unchanged
- Gradual rollout possible

### Performance Impact
- Minimal overhead (< 5ms per operation)
- Caching to prevent repeated validation
- Lazy initialization

### Error Handling
- Graceful degradation
- Clear error messages
- Recovery suggestions

## Success Metrics

1. **Functionality**: All tools work without explicit repo_path
2. **Performance**: < 5ms overhead per operation
3. **Testing**: 100% test coverage for new code
4. **Compatibility**: Zero breaking changes
5. **Adoption**: Positive user feedback

## Conclusion

This implementation plan provides a clear path to adding the Global Context Provider to the Commit Helper MCP. The phased approach ensures backward compatibility while delivering the benefits of automatic repository detection.
