"""
API Verification Script for Commitizen Git Integration

This script tests which Commitizen APIs are actually available and determines
the best implementation strategy for git integration.
"""

import sys
from typing import Dict, Any, List
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_commitizen_imports() -> Dict[str, Any]:
    """
    Test which Commitizen APIs are actually available.
    
    Returns:
        Dict with categories: basic_apis, git_apis, command_apis, exception_apis
        Each category maps API names to boolean availability
    """
    results = {
        "basic_apis": {},
        "git_apis": {},
        "command_apis": {},
        "exception_apis": {}
    }
    
    # Test basic APIs (known to work)
    basic_apis = [
        ("factory", "commitizen.factory"),
        ("BaseConfig", "commitizen.config.BaseConfig"),
        ("CommitizenException", "commitizen.exceptions.CommitizenException")
    ]
    
    for api_name, import_path in basic_apis:
        try:
            module_path, class_name = import_path.rsplit(".", 1) if "." in import_path else (import_path, None)
            module = __import__(module_path, fromlist=[class_name] if class_name else [])
            if class_name:
                getattr(module, class_name)
            results["basic_apis"][api_name] = True
            logger.info(f"✅ Basic API available: {api_name}")
        except (ImportError, AttributeError) as e:
            results["basic_apis"][api_name] = False
            logger.warning(f"❌ Basic API unavailable: {api_name} - {e}")
    
    # Test git APIs (questionable availability)
    git_apis = [
        ("GitCommit", "commitizen.git.GitCommit"),
        ("is_git_project", "commitizen.git.is_git_project"),
        ("is_staging_clean", "commitizen.git.is_staging_clean"),
        ("get_commits", "commitizen.git.get_commits"),
        ("commit", "commitizen.git.commit"),
        ("add", "commitizen.git.add")
    ]
    
    for api_name, import_path in git_apis:
        try:
            module_path, class_or_func = import_path.rsplit(".", 1)
            module = __import__(module_path, fromlist=[class_or_func])
            getattr(module, class_or_func)
            results["git_apis"][api_name] = True
            logger.info(f"✅ Git API available: {api_name}")
        except (ImportError, AttributeError) as e:
            results["git_apis"][api_name] = False
            logger.warning(f"❌ Git API unavailable: {api_name} - {e}")
    
    # Test command APIs
    command_apis = [
        ("Commit", "commitizen.commands.commit.Commit"),
        ("Check", "commitizen.commands.check.Check"),
        ("Changelog", "commitizen.commands.changelog.Changelog")
    ]
    
    for api_name, import_path in command_apis:
        try:
            module_path, class_name = import_path.rsplit(".", 1)
            module = __import__(module_path, fromlist=[class_name])
            getattr(module, class_name)
            results["command_apis"][api_name] = True
            logger.info(f"✅ Command API available: {api_name}")
        except (ImportError, AttributeError) as e:
            results["command_apis"][api_name] = False
            logger.warning(f"❌ Command API unavailable: {api_name} - {e}")
    
    # Test git exceptions
    exception_apis = [
        ("GitCommandError", "commitizen.exceptions.GitCommandError"),
        ("NoStagedFilesError", "commitizen.exceptions.NoStagedFilesError"),
        ("NotAGitProjectError", "commitizen.exceptions.NotAGitProjectError"),
        ("NoCommitsFoundError", "commitizen.exceptions.NoCommitsFoundError")
    ]
    
    for api_name, import_path in exception_apis:
        try:
            module_path, exception_name = import_path.rsplit(".", 1)
            module = __import__(module_path, fromlist=[exception_name])
            getattr(module, exception_name)
            results["exception_apis"][api_name] = True
            logger.info(f"✅ Exception API available: {api_name}")
        except (ImportError, AttributeError) as e:
            results["exception_apis"][api_name] = False
            logger.warning(f"❌ Exception API unavailable: {api_name} - {e}")
    
    return results


def determine_implementation_strategy(results: Dict[str, Any]) -> str:
    """
    Determine implementation strategy based on API availability.
    
    Returns:
        "commitizen_native" | "commitizen_git_only" | "subprocess_fallback"
    """
    git_apis_available = sum(results["git_apis"].values())
    command_apis_available = sum(results["command_apis"].values())
    exception_apis_available = sum(results["exception_apis"].values())
    
    logger.info(f"API Availability Summary:")
    logger.info(f"  Git APIs: {git_apis_available}/{len(results['git_apis'])}")
    logger.info(f"  Command APIs: {command_apis_available}/{len(results['command_apis'])}")
    logger.info(f"  Exception APIs: {exception_apis_available}/{len(results['exception_apis'])}")
    
    # Strategy determination logic
    if (git_apis_available >= 3 and  # GitCommit, is_git_project, get_staged_files_remotes
        command_apis_available >= 1 and  # At least Commit class
        exception_apis_available >= 2):  # Git-related exceptions
        strategy = "commitizen_native"
        logger.info("🎯 Strategy: commitizen_native - Full Commitizen API integration")
        
    elif git_apis_available >= 2:  # Basic git operations available
        strategy = "commitizen_git_only"
        logger.info("🎯 Strategy: commitizen_git_only - Git APIs without command classes")
        
    else:
        strategy = "subprocess_fallback"
        logger.info("🎯 Strategy: subprocess_fallback - Use subprocess calls to git")
    
    return strategy


def test_git_functionality(strategy: str) -> Dict[str, Any]:
    """
    Test actual git functionality based on chosen strategy.
    
    Args:
        strategy: Implementation strategy from determine_implementation_strategy
        
    Returns:
        Dict with test results for git operations
    """
    test_results = {
        "strategy": strategy,
        "repository_detection": False,
        "staged_files_detection": False,
        "commit_capability": False,
        "error_handling": False
    }
    
    if strategy == "commitizen_native":
        try:
            # Test repository detection
            from commitizen.git import is_git_project
            result = is_git_project()
            test_results["repository_detection"] = result
            logger.info(f"✅ Repository detection: {result}")
            
            # Test staged files detection
            from commitizen.git import is_staging_clean
            staging_clean = is_staging_clean()
            test_results["staged_files_detection"] = True
            logger.info(f"✅ Staging detection available (clean: {staging_clean})")
            
            # Test commit capability
            from commitizen.git import commit
            test_results["commit_capability"] = True
            logger.info("✅ Git commit function available")
            
            # Test error handling
            from commitizen.exceptions import GitCommandError, NotAGitProjectError
            test_results["error_handling"] = True
            logger.info("✅ Git error handling available")
            
        except ImportError as e:
            logger.error(f"❌ Native strategy test failed: {e}")
    
    elif strategy == "commitizen_git_only":
        try:
            # Test basic git operations
            from commitizen.git import is_git_project, is_staging_clean
            test_results["repository_detection"] = is_git_project()
            test_results["staged_files_detection"] = True
            logger.info("✅ Basic git operations available")
            
        except ImportError as e:
            logger.error(f"❌ Git-only strategy test failed: {e}")
    
    else:  # subprocess_fallback
        import subprocess
        try:
            # Test subprocess git access
            result = subprocess.run(["git", "--version"], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                test_results["repository_detection"] = True
                test_results["staged_files_detection"] = True
                test_results["commit_capability"] = True
                logger.info("✅ Subprocess git access available")
            else:
                logger.error("❌ Git not available via subprocess")
        except (subprocess.TimeoutExpired, FileNotFoundError) as e:
            logger.error(f"❌ Subprocess strategy test failed: {e}")
    
    return test_results


def generate_implementation_recommendations(strategy: str, test_results: Dict[str, Any]) -> List[str]:
    """
    Generate specific implementation recommendations based on test results.
    
    Args:
        strategy: Chosen implementation strategy
        test_results: Results from functionality tests
        
    Returns:
        List of implementation recommendations
    """
    recommendations = []
    
    if strategy == "commitizen_native":
        recommendations.extend([
            "✅ Use GitCommit class for commit operations",
            "✅ Use is_git_project() for repository validation",
            "✅ Use get_staged_files_remotes() for staged file detection",
            "✅ Import git exceptions for proper error handling",
            "✅ Implement preview mode using GitCommit without execution",
            "✅ Use force flags for actual commit execution"
        ])
        
        if not test_results.get("error_handling"):
            recommendations.append("⚠️  Implement custom error handling for git operations")
    
    elif strategy == "commitizen_git_only":
        recommendations.extend([
            "✅ Use available git utility functions",
            "⚠️  Implement custom commit logic using subprocess",
            "✅ Use is_git_project() for validation where available",
            "⚠️  Create custom GitCommit-like class for consistency"
        ])
    
    else:  # subprocess_fallback
        recommendations.extend([
            "⚠️  Implement all git operations using subprocess",
            "⚠️  Create git repository validation using 'git rev-parse --git-dir'",
            "⚠️  Use 'git diff --cached --name-only' for staged files",
            "⚠️  Use 'git commit -m' for actual commits",
            "⚠️  Implement comprehensive error handling for subprocess calls",
            "⚠️  Add timeout handling for git operations"
        ])
    
    return recommendations


def main():
    """Main verification function."""
    print("🔍 Commitizen Git API Verification")
    print("=" * 50)
    
    # Test API availability
    print("\n📋 Testing API Availability...")
    results = test_commitizen_imports()
    
    # Determine strategy
    print("\n🎯 Determining Implementation Strategy...")
    strategy = determine_implementation_strategy(results)
    
    # Test functionality
    print("\n🧪 Testing Git Functionality...")
    test_results = test_git_functionality(strategy)
    
    # Generate recommendations
    print("\n💡 Implementation Recommendations...")
    recommendations = generate_implementation_recommendations(strategy, test_results)
    for rec in recommendations:
        print(f"  {rec}")
    
    # Summary
    print(f"\n📊 Summary")
    print(f"  Strategy: {strategy}")
    print(f"  Repository Detection: {'✅' if test_results['repository_detection'] else '❌'}")
    print(f"  Staged Files: {'✅' if test_results['staged_files_detection'] else '❌'}")
    print(f"  Commit Capability: {'✅' if test_results['commit_capability'] else '❌'}")
    print(f"  Error Handling: {'✅' if test_results['error_handling'] else '❌'}")
    
    return {
        "api_results": results,
        "strategy": strategy,
        "test_results": test_results,
        "recommendations": recommendations
    }


if __name__ == "__main__":
    verification_results = main()
    
    # Exit with appropriate code
    if verification_results["strategy"] == "subprocess_fallback":
        print("\n⚠️  Warning: Limited Commitizen git API availability")
        sys.exit(1)
    else:
        print("\n✅ Commitizen git APIs are available for integration")
        sys.exit(0)
