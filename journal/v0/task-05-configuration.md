# Task 05: Configuration and Testing

## Objective
Configure the project for proper Commitizen integration, add entry points, and perform comprehensive testing of the MCP connector functionality.

## Current State
- MCP connector script is implemented (from Task 04)
- Custom Commitizen plugin is implemented (from Task 03)
- Plugin package structure exists (from Task 02)
- Dependencies are configured (from Task 01)

## Task Details

### 1. Complete pyproject.toml Configuration
Update `pyproject.toml` to include all necessary configuration sections:

```toml
[project]
name = "commitizen-mcp-connector"
version = "0.1.0"
description = "MCP connector for Commitizen with custom plugin for structured commit message generation"
readme = "README.md"
requires-python = ">=3.13"
authors = [
    {name = "MCP Connector Team", email = "team@example.com"}
]
license = {text = "MIT"}
keywords = ["commitizen", "mcp", "commit", "git", "json-rpc"]
classifiers = [
    "Development Status :: 3 - Alpha",
    "Intended Audience :: Developers",
    "License :: OSI Approved :: MIT License",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.13",
    "Topic :: Software Development :: Version Control :: Git",
]
dependencies = [
    "commitizen>=3.0.0",
    "questionary>=2.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "black>=23.0.0",
    "ruff>=0.1.0",
]

[project.entry-points."commitizen.plugin"]
mcp_cz = "cz_mcp_plugin.mcp_cz:McpCz"

[project.scripts]
mcp-connector = "mcp_connector:main"

[tool.commitizen]
name = "mcp_cz"
version_provider = "pep621"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.black]
line-length = 88
target-version = ['py313']

[tool.ruff]
target-version = "py313"
line-length = 88
```

### 2. Install Dependencies and Test Plugin
Run the following commands to install and test:

```bash
# Install the project in development mode
uv pip install -e .

# Test the plugin directly
cz --name mcp_cz example
cz --name mcp_cz schema

# Test commit message generation (dry run)
cz commit --name mcp_cz --dry-run
```

### 3. Create Test JSON-RPC Requests
Create test files for manual testing:

**test_requests/generate_commit.json:**
```json
{
    "jsonrpc": "2.0",
    "id": "1",
    "method": "generate_commit_message",
    "params": {}
}
```

**test_requests/get_plugin_info.json:**
```json
{
    "jsonrpc": "2.0",
    "id": "2",
    "method": "get_plugin_info",
    "params": {}
}
```

**test_requests/invalid_method.json:**
```json
{
    "jsonrpc": "2.0",
    "id": "3",
    "method": "invalid_method",
    "params": {}
}
```

### 4. Test MCP Connector Script
Test the connector with the JSON files:

```bash
# Make the script executable
chmod +x mcp_connector.py

# Test with different requests
cat test_requests/get_plugin_info.json | python mcp_connector.py
cat test_requests/generate_commit.json | python mcp_connector.py
cat test_requests/invalid_method.json | python mcp_connector.py
```

### 5. Create Simple Test Script
Create `test_connector.py` for automated testing:

```python
#!/usr/bin/env python3
"""
Simple test script for the MCP connector.
"""

import json
import subprocess
import sys
from pathlib import Path


def test_connector(test_file: str, description: str):
    """Test the connector with a specific JSON request file."""
    print(f"\n=== Testing: {description} ===")
    
    try:
        with open(test_file, 'r') as f:
            request_data = f.read()
        
        print(f"Request: {request_data.strip()}")
        
        result = subprocess.run(
            [sys.executable, "mcp_connector.py"],
            input=request_data,
            capture_output=True,
            text=True,
            timeout=10
        )
        
        print(f"Return code: {result.returncode}")
        print(f"Response: {result.stdout.strip()}")
        
        if result.stderr:
            print(f"Stderr: {result.stderr.strip()}")
        
        # Validate JSON response
        try:
            response = json.loads(result.stdout)
            print("✅ Valid JSON response")
            
            if "result" in response:
                print("✅ Success response")
            elif "error" in response:
                print("⚠️  Error response (expected for some tests)")
            
        except json.JSONDecodeError:
            print("❌ Invalid JSON response")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")


def main():
    """Run all tests."""
    print("MCP Connector Test Suite")
    print("=" * 40)
    
    # Ensure test directory exists
    Path("test_requests").mkdir(exist_ok=True)
    
    # Test cases
    test_cases = [
        ("test_requests/get_plugin_info.json", "Get Plugin Info"),
        ("test_requests/generate_commit.json", "Generate Commit Message"),
        ("test_requests/invalid_method.json", "Invalid Method"),
    ]
    
    for test_file, description in test_cases:
        if Path(test_file).exists():
            test_connector(test_file, description)
        else:
            print(f"\n⚠️  Test file {test_file} not found, skipping...")
    
    print("\n" + "=" * 40)
    print("Test suite completed")


if __name__ == "__main__":
    main()
```

## Expected Deliverables

### Files to Create/Update:
1. ✅ Complete `pyproject.toml` with all configurations
2. ✅ `test_requests/` directory with JSON test files
3. ✅ `test_connector.py` automated test script
4. ✅ Verified plugin installation and functionality
5. ✅ Tested JSON-RPC communication
6. ✅ Executable permissions on scripts

## Success Criteria
- [ ] `pyproject.toml` is complete with all necessary sections
- [ ] Plugin can be installed with `uv pip install -e .`
- [ ] Commitizen recognizes the custom plugin
- [ ] MCP connector responds to JSON-RPC requests correctly
- [ ] All test cases pass (success and error scenarios)
- [ ] Scripts have proper executable permissions
- [ ] Logging works correctly without interfering with JSON output

## Next Task
After completion, proceed to Task 06: Documentation

## Notes
- Test both success and error scenarios
- Ensure JSON-RPC responses are properly formatted
- Verify that logging goes to stderr/file, not stdout
- The plugin should work both standalone and through the connector
- Test with various commit types and scenarios
- Ensure the connector handles malformed JSON gracefully
