# Testing Strategy: Global Context Provider

## Overview

Testing the Global Context Provider requires a comprehensive approach that covers unit tests, integration tests, end-to-end tests, and performance tests. The singleton pattern presents unique challenges that require careful test isolation.

## Test Categories

### 1. Unit Tests

Unit tests focus on testing individual components in isolation:

#### Core Functionality Tests
- Test singleton pattern implementation
- Test repository path detection from environment variables
- Test repository path detection from current working directory
- Test repository validation for various scenarios
- Test git repository detection
- Test context update methods
- Test client info handling

#### Validation Method Tests
- Test `validate_repository_for_operation()` with valid/invalid repositories
- Test `validate_git_for_operation()` with git/non-git repositories
- Test repository status reporting

#### Convenience Function Tests
- Test `get_repository_path()` function
- Test `validate_repository_for_operation()` helper function
- Test `validate_git_for_operation()` helper function

### 2. Integration Tests

Integration tests verify the context provider works correctly with other components:

#### Tool Integration Tests
- Test MCP tools using context provider for repository path
- Test error handling in tools when context provider reports invalid repository
- Test tools with explicit repository path parameter (should override context)
- Test tools with environment variable set (should use environment)

#### Service Integration Tests
- Test integration with CommitzenService
- Test integration with GitPythonCore
- Test integration with RepositoryManager

#### MCP Server Integration Tests
- Test `handle_connect()` updates context with client info
- Test client-provided repository path overrides defaults
- Test tool registration with context-aware implementations

### 3. End-to-End Tests

End-to-end tests verify the entire system works together:

#### Real Repository Tests
- Test with actual git repositories
- Test with non-git directories
- Test with invalid paths

#### Tool Execution Tests
- Test git tools using context provider with real repositories
- Test message tools using context provider
- Test workflow tools using context provider

#### Error Handling Tests
- Test graceful degradation with invalid repositories
- Test helpful error messages
- Test recovery suggestions
- Test permission denied errors (no read access to repository)
- Test handling of restricted system directories
- Test appropriate error messages for permission issues

### 4. Performance Tests

Performance tests ensure the context provider doesn't introduce overhead:

#### Initialization Performance
- Measure context provider initialization time
- Verify singleton pattern prevents redundant initialization

#### Caching Performance
- Test repeated validation calls don't re-validate unnecessarily
- Test repository status caching

#### Tool Execution Performance
- Compare performance with/without context provider
- Measure overhead of context validation

### 5. Edge Case Tests

Edge case tests verify the system handles unusual situations:

#### Path Edge Cases
- Test with unusual paths (spaces, special characters)
- Test with very long paths
- Test with relative paths

#### Environment Edge Cases
- Test with conflicting environment variables
- Test with invalid environment variable values

#### Concurrency Tests
- Test context provider with concurrent tool calls
- Test thread safety of singleton pattern

### 6. Mock-Based Tests

Mock-based tests isolate components for focused testing:

#### Filesystem Mocks
- Mock filesystem operations to test without actual files
- Test various filesystem error conditions
- Test permission denied scenarios (no read access)
- Test permission denied for write operations
- Test handling of restricted directories

#### Service Mocks
- Mock services to test context provider integration
- Test service initialization with context-provided paths

#### MCP Client Mocks
- Mock client connections with various context information
- Test client-provided repository information handling

## Test Implementation Approach

1. **Fixture-Based Setup**: Use pytest fixtures for test setup and teardown
2. **Dependency Injection**: Use patch/mock to inject dependencies
3. **Isolation**: Reset context provider between tests
4. **Comprehensive Coverage**: Test all code paths and error conditions
5. **Real-World Scenarios**: Include tests with actual repositories

## Test Organization

```
tests/
├── unit/
│   └── context/
│       ├── test_context_provider.py       # Unit tests for provider
│       └── test_convenience_functions.py  # Tests for helper functions
├── integration/
│   └── context/
│       ├── test_tool_integration.py       # Tests with MCP tools
│       └── test_service_integration.py    # Tests with services
└── end_to_end/
    └── context/
        ├── test_real_repositories.py      # Tests with real repos
        └── test_error_handling.py         # Error handling tests
```

## Key Testing Considerations

1. **Reset Between Tests**: The singleton pattern requires careful state management between tests
2. **Environment Variables**: Tests must manage environment variables carefully
3. **Filesystem Access**: Some tests require real filesystem access, others should use mocks
4. **Error Injection**: Deliberately inject errors to test handling
5. **Performance Measurement**: Include timing assertions for performance-critical paths

## Test Isolation Strategies

### Pytest Fixture for Isolation

```python
@pytest.fixture
def isolated_provider():
    """Provide isolated context provider for testing."""
    # Store original
    original = GlobalContextProvider._instance
    
    # Reset for test
    GlobalContextProvider._instance = None
    
    # Create test instance
    test_instance = GlobalContextProvider()
    
    # Yield to test
    yield test_instance
    
    # Restore original
    GlobalContextProvider._instance = original
```

### Context Manager for Temporary Replacement

```python
@contextmanager
def temporary_provider(**context_params):
    """Temporarily replace global provider with test instance."""
    original = GlobalContextProvider._instance
    
    # Create new provider with specified context
    GlobalContextProvider._instance = None
    provider = GlobalContextProvider()
    if context_params:
        provider._context = RepositoryContext(**context_params)
    
    # Replace global instance
    GlobalContextProvider._instance = provider
    
    try:
        yield provider
    finally:
        # Restore original
        GlobalContextProvider._instance = original
```

This comprehensive testing approach ensures the Global Context Provider works correctly, handles errors gracefully, and integrates properly with all components of the system.
