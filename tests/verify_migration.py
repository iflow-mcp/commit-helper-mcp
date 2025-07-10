#!/usr/bin/env python
"""
Test Migration Verification Script

This script verifies that all tests pass in the new test structure.
It runs the tests in the new structure and reports any failures.

Usage:
    uv run python tests/verify_migration.py
"""

import subprocess
import sys
import os
from pathlib import Path
from typing import List, Dict, Any, Tuple


def run_command(command: List[str]) -> Tuple[int, str, str]:
    """Run a command and return exit code, stdout, and stderr."""
    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    stdout, stderr = process.communicate()
    return process.returncode, stdout, stderr


def print_section(title: str):
    """Print a section title."""
    print("\n" + "=" * 80)
    print(f" {title} ".center(80, "="))
    print("=" * 80 + "\n")


def verify_test_structure():
    """Verify that the test structure is correct."""
    print_section("Verifying Test Structure")
    
    # Check for required directories
    required_dirs = [
        "tests/unit",
        "tests/unit/services",
        "tests/unit/server",
        "tests/unit/config",
        "tests/integration",
        "tests/integration/git_operations",
        "tests/integration/mcp_protocol",
        "tests/integration/end_to_end",
        "tests/fixtures",
        "tests/utils"
    ]
    
    for directory in required_dirs:
        if not Path(directory).exists():
            print(f"❌ Missing directory: {directory}")
        else:
            print(f"✅ Directory exists: {directory}")
    
    # Check for required files
    required_files = [
        "tests/conftest.py",
        "tests/fixtures/git_repositories.py",
        "tests/fixtures/commitizen_configs.py",
        "tests/fixtures/mock_services.py",
        "tests/fixtures/test_data.py",
        "tests/utils/assertions.py",
        "tests/utils/helpers.py",
        "tests/utils/mocks.py"
    ]
    
    for file in required_files:
        if not Path(file).exists():
            print(f"❌ Missing file: {file}")
        else:
            print(f"✅ File exists: {file}")


def run_tests_by_category():
    """Run tests by category and report results."""
    print_section("Running Tests by Category")
    
    categories = [
        ("All Tests", ["uv", "run", "pytest"]),
        ("Unit Tests", ["uv", "run", "pytest", "-m", "unit"]),
        ("Integration Tests", ["uv", "run", "pytest", "-m", "integration"]),
        ("End-to-End Tests", ["uv", "run", "pytest", "-m", "e2e"])
    ]
    
    for name, command in categories:
        print(f"Running {name}...")
        returncode, stdout, stderr = run_command(command)
        
        if returncode == 0:
            print(f"✅ {name} passed")
        else:
            print(f"❌ {name} failed with exit code {returncode}")
            print("\nStdout:")
            print(stdout)
            print("\nStderr:")
            print(stderr)


def check_test_coverage():
    """Check test coverage and report results."""
    print_section("Checking Test Coverage")
    
    command = ["uv", "run", "pytest", "--cov=src/commit_helper_mcp", "--cov-report=term"]
    returncode, stdout, stderr = run_command(command)
    
    if returncode == 0:
        print("✅ Coverage report generated successfully")
        # Extract coverage percentage from output
        for line in stdout.splitlines():
            if "TOTAL" in line:
                print(f"Coverage: {line}")
    else:
        print("❌ Failed to generate coverage report")
        print("\nStdout:")
        print(stdout)
        print("\nStderr:")
        print(stderr)


def check_migration_status():
    """Check migration status from MIGRATION_STATUS.md."""
    print_section("Checking Migration Status")
    
    migration_status_file = Path("tests/MIGRATION_STATUS.md")
    if not migration_status_file.exists():
        print("❌ Migration status file not found")
        return
    
    content = migration_status_file.read_text()
    
    # Count completed and in-progress items
    completed = content.count("✅ Complete")
    in_progress = content.count("🔄 In Progress")
    total = completed + in_progress
    
    print(f"Migration Progress: {completed}/{total} files ({completed/total*100:.1f}%)")
    print(f"- ✅ Completed: {completed}")
    print(f"- 🔄 In Progress: {in_progress}")


def main():
    """Main function."""
    print_section("Test Migration Verification")
    print("This script verifies that all tests pass in the new test structure.")
    
    verify_test_structure()
    check_migration_status()
    run_tests_by_category()
    check_test_coverage()
    
    print_section("Verification Complete")
    print("Review the results above to determine if the migration was successful.")
    print("If all tests pass, you can proceed with removing the old test files.")


if __name__ == "__main__":
    main()
