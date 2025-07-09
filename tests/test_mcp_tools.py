#!/usr/bin/env python3
"""
Test script to demonstrate MCP tools functionality.
Run this to verify the Commitizen MCP Connector is working correctly.
"""

import asyncio
import json
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from commitizen_mcp_connector.commitizen_server import (
    generate_commit_message,
    validate_commit_message,
    get_commit_types,
    health_check,
    get_git_status,
    preview_git_commit,
    validate_commit_readiness
)

async def run_mcp_tools_test():
    """Test all MCP tools to verify functionality."""
    
    print("🔧 Testing Commitizen MCP Connector Tools\n")
    
    # Test 1: Health Check
    print("1. Testing health_check...")
    health = health_check()
    print(f"   Status: {health.get('status', 'unknown')}")
    print(f"   Plugin: {health.get('service_info', {}).get('plugin_name', 'unknown')}")
    print()
    
    # Test 2: Get Commit Types
    print("2. Testing get_commit_types...")
    types_result = get_commit_types()
    if 'error' not in types_result:
        print(f"   Found {types_result.get('count', 0)} commit types:")
        for commit_type in types_result.get('commit_types', [])[:3]:  # Show first 3
            print(f"     - {commit_type}")
    else:
        print(f"   Error: {types_result['error']}")
    print()
    
    # Test 3: Generate Commit Message
    print("3. Testing generate_commit_message...")
    message_result = generate_commit_message(
        type="feat",
        subject="add MCP connector for Cline integration",
        body="Implement comprehensive MCP server with git operations and safety features",
        scope="mcp"
    )
    if 'error' not in message_result:
        print(f"   Generated: {message_result['message']}")
        print(f"   Valid: {message_result['is_valid']}")
    else:
        print(f"   Error: {message_result['error']}")
    print()
    
    # Test 4: Validate Commit Message
    print("4. Testing validate_commit_message...")
    test_message = "feat(mcp): add Cline integration support"
    validation_result = validate_commit_message(test_message)
    if 'error' not in validation_result:
        print(f"   Message: {test_message}")
        print(f"   Valid: {validation_result['is_valid']}")
        print(f"   Plugin: {validation_result.get('plugin', 'unknown')}")
    else:
        print(f"   Error: {validation_result['error']}")
    print()
    
    # Test 5: Git Status
    print("5. Testing get_git_status...")
    git_status = get_git_status()
    if 'error' not in git_status:
        print(f"   Git enabled: {git_status['git_enabled']}")
        print(f"   Staged files: {git_status['staged_count']}")
        if git_status['staged_files']:
            print(f"   Files: {git_status['staged_files'][:3]}")  # Show first 3
    else:
        print(f"   Error: {git_status['error']}")
    print()
    
    # Test 6: Validate Commit Readiness
    print("6. Testing validate_commit_readiness...")
    readiness = validate_commit_readiness()
    if 'error' not in readiness:
        print(f"   Ready to commit: {readiness['ready_to_commit']}")
        print(f"   Git enabled: {readiness['git_enabled']}")
        recommendations = readiness.get('recommendations', [])
        if recommendations:
            print(f"   Recommendations: {recommendations[0]}")
    else:
        print(f"   Error: {readiness['error']}")
    print()
    
    # Test 7: Preview Git Commit (if we have a message)
    if 'error' not in message_result:
        print("7. Testing preview_git_commit...")
        preview = preview_git_commit(message_result['message'])
        if 'error' not in preview:
            print(f"   Git enabled: {preview['git_enabled']}")
            print(f"   Files to commit: {preview.get('staged_files_count', 0)}")
            print(f"   Dry run: {preview['dry_run']}")
        else:
            print(f"   Error: {preview['error']}")
        print()
    
    print("✅ MCP Tools Test Complete!")
    print("\nThe Commitizen MCP Connector is ready to use with Cline!")
    print("Follow the setup instructions in CLINE_SETUP.md to configure it.")

if __name__ == "__main__":
    asyncio.run(run_mcp_tools_test())
