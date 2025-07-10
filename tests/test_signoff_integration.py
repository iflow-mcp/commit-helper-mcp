#!/usr/bin/env python3
"""
Integration test for signoff functionality

Tests that execute_git_commit actually produces commits with signoff in the message.
"""

import sys
import os
import pytest
import tempfile
import shutil
import subprocess
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from commitizen_mcp_connector.commitizen_server import execute_git_commit


@pytest.fixture
def isolated_git_repo():
    """Create an isolated git repository for testing"""
    # Store original working directory and environment safely
    try:
        original_cwd = os.getcwd()
    except FileNotFoundError:
        # If current directory was deleted, use a safe fallback
        original_cwd = Path(__file__).parent.parent.absolute()
    
    original_env = os.environ.copy()
    
    # Create temporary directory
    temp_dir = tempfile.mkdtemp()
    repo_path = Path(temp_dir)
    
    try:
        # Initialize git repository
        subprocess.run(['git', 'init'], cwd=repo_path, check=True, capture_output=True)
        subprocess.run(['git', 'config', 'user.name', 'Test User'], cwd=repo_path, check=True)
        subprocess.run(['git', 'config', 'user.email', 'test@example.com'], cwd=repo_path, check=True)
        
        # Create and stage a test file
        test_file = repo_path / 'test.txt'
        test_file.write_text('test content')
        subprocess.run(['git', 'add', 'test.txt'], cwd=repo_path, check=True)
        
        # Verify git repository is properly set up
        status_result = subprocess.run(['git', 'status', '--porcelain'], cwd=repo_path, capture_output=True, text=True)
        if status_result.returncode != 0:
            pytest.skip(f"Failed to set up git repository: {status_result.stderr}")
        
        yield repo_path
        
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        pytest.skip(f"Git not available or failed to set up repository: {e}")
    finally:
        # Restore original environment safely
        try:
            os.chdir(original_cwd)
        except (FileNotFoundError, OSError):
            # If original directory was deleted, change to a safe directory
            os.chdir(Path(__file__).parent.parent.absolute())
        
        os.environ.clear()
        os.environ.update(original_env)
        
        # Clean up temporary directory
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)


@pytest.mark.integration
class TestSignoffIntegration:
    """Integration tests that verify signoff actually appears in commit messages"""
    
    def get_last_commit_message(self):
        """Get the full commit message of the last commit"""
        result = subprocess.run(
            ['git', 'log', '-1', '--pretty=format:%B'],
            cwd=self.repo_path,
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    
    def test_execute_git_commit_with_default_signoff(self, isolated_git_repo):
        """Test that execute_git_commit with default signoff=True produces signoff in commit message"""
        repo_path = isolated_git_repo
        
        # Create and stage a new file for this test
        test_file = repo_path / 'test_default_signoff.txt'
        test_file.write_text('test content for default signoff')
        subprocess.run(['git', 'add', 'test_default_signoff.txt'], cwd=repo_path, check=True)
        
        # Execute commit with default signoff (should be True)
        result = execute_git_commit(
            message="feat: test commit with default signoff",
            repo_path=str(repo_path),
            force_execute=True
        )
        
        # Verify the commit was successful
        if not result['success']:
            print(f"Commit failed: {result}")
        assert result['success'] is True
        assert result['executed'] is True
        
        # Get the actual commit message
        commit_result = subprocess.run(
            ['git', 'log', '-1', '--pretty=format:%B'],
            cwd=repo_path,
            capture_output=True,
            text=True,
            check=True
        )
        commit_message = commit_result.stdout.strip()
        
        # Verify the commit message contains signoff
        assert 'Signed-off-by: Test User <test@example.com>' in commit_message
        assert commit_message.startswith('feat: test commit with default signoff')
    
    def test_execute_git_commit_with_explicit_signoff_true(self, isolated_git_repo):
        """Test that execute_git_commit with explicit sign_off=True produces signoff"""
        repo_path = isolated_git_repo
        
        # Create and stage a new file for this test
        test_file = repo_path / 'test_explicit_signoff.txt'
        test_file.write_text('test content for explicit signoff')
        subprocess.run(['git', 'add', 'test_explicit_signoff.txt'], cwd=repo_path, check=True)
        
        # Execute commit with explicit signoff=True
        result = execute_git_commit(
            message="fix: test commit with explicit signoff true",
            repo_path=str(repo_path),
            sign_off=True,
            force_execute=True
        )
        
        # Verify the commit was successful
        assert result['success'] is True
        assert result['executed'] is True
        
        # Get the actual commit message
        commit_result = subprocess.run(
            ['git', 'log', '-1', '--pretty=format:%B'],
            cwd=repo_path,
            capture_output=True,
            text=True,
            check=True
        )
        commit_message = commit_result.stdout.strip()
        
        # Verify the commit message contains signoff
        assert 'Signed-off-by: Test User <test@example.com>' in commit_message
        assert commit_message.startswith('fix: test commit with explicit signoff true')
    
    def test_execute_git_commit_with_signoff_false(self, isolated_git_repo):
        """Test that execute_git_commit with sign_off=False does NOT produce signoff"""
        repo_path = isolated_git_repo
        
        # Create and stage a new file for this test
        test_file = repo_path / 'test_no_signoff.txt'
        test_file.write_text('test content without signoff')
        subprocess.run(['git', 'add', 'test_no_signoff.txt'], cwd=repo_path, check=True)
        
        # Execute commit with explicit signoff=False
        result = execute_git_commit(
            message="docs: test commit without signoff",
            repo_path=str(repo_path),
            sign_off=False,
            force_execute=True
        )
        
        # Verify the commit was successful
        assert result['success'] is True
        assert result['executed'] is True
        
        # Get the actual commit message
        commit_result = subprocess.run(
            ['git', 'log', '-1', '--pretty=format:%B'],
            cwd=repo_path,
            capture_output=True,
            text=True,
            check=True
        )
        commit_message = commit_result.stdout.strip()
        
        # Verify the commit message does NOT contain signoff
        assert 'Signed-off-by:' not in commit_message
        assert commit_message.strip() == 'docs: test commit without signoff'
    
    def test_multiple_commits_with_different_signoff_settings(self, isolated_git_repo):
        """Test multiple commits with different signoff settings"""
        repo_path = isolated_git_repo
        
        # First commit with signoff (default)
        result1 = execute_git_commit(
            message="feat: first commit with signoff",
            repo_path=str(repo_path),
            force_execute=True
        )
        assert result1['success'] is True
        
        # Create and stage another file
        test_file2 = repo_path / 'test2.txt'
        test_file2.write_text('test content 2')
        subprocess.run(['git', 'add', 'test2.txt'], cwd=repo_path, check=True)
        
        # Second commit without signoff
        result2 = execute_git_commit(
            message="fix: second commit without signoff",
            repo_path=str(repo_path),
            sign_off=False,
            force_execute=True
        )
        assert result2['success'] is True
        
        # Create and stage another file
        test_file3 = repo_path / 'test3.txt'
        test_file3.write_text('test content 3')
        subprocess.run(['git', 'add', 'test3.txt'], cwd=repo_path, check=True)
        
        # Third commit with explicit signoff
        result3 = execute_git_commit(
            message="docs: third commit with explicit signoff",
            repo_path=str(repo_path),
            sign_off=True,
            force_execute=True
        )
        assert result3['success'] is True
        
        # Verify each commit individually (more reliable than parsing combined output)
        
        # Get the most recent commit (third commit)
        result3_msg = subprocess.run(
            ['git', 'log', '-1', '--pretty=format:%B'],
            cwd=repo_path,
            capture_output=True,
            text=True,
            check=True
        ).stdout.strip()
        
        # Third commit (most recent) - should have signoff
        assert 'docs: third commit with explicit signoff' in result3_msg
        assert 'Signed-off-by: Test User <test@example.com>' in result3_msg
        
        # Get the second commit
        result2_msg = subprocess.run(
            ['git', 'log', '--skip=1', '-1', '--pretty=format:%B'],
            cwd=repo_path,
            capture_output=True,
            text=True,
            check=True
        ).stdout.strip()
        
        # Second commit - should NOT have signoff
        assert 'fix: second commit without signoff' in result2_msg
        assert 'Signed-off-by:' not in result2_msg
        
        # Get the first commit
        result1_msg = subprocess.run(
            ['git', 'log', '--skip=2', '-1', '--pretty=format:%B'],
            cwd=repo_path,
            capture_output=True,
            text=True,
            check=True
        ).stdout.strip()
        
        # First commit - should have signoff
        assert 'feat: first commit with signoff' in result1_msg
        assert 'Signed-off-by: Test User <test@example.com>' in result1_msg


def run_manual_integration_test():
    """Run manual integration test with detailed output"""
    print("🔍 Testing Signoff Integration")
    print("=" * 50)
    
    # Create temporary test environment
    temp_dir = tempfile.mkdtemp()
    repo_path = Path(temp_dir)
    
    try:
        print(f"\n📁 Created temporary repo: {repo_path}")
        
        # Initialize git repository
        subprocess.run(['git', 'init'], cwd=repo_path, check=True, capture_output=True)
        subprocess.run(['git', 'config', 'user.name', 'Test User'], cwd=repo_path, check=True)
        subprocess.run(['git', 'config', 'user.email', 'test@example.com'], cwd=repo_path, check=True)
        
        # Create and stage a test file
        test_file = repo_path / 'test.txt'
        test_file.write_text('test content for signoff integration test')
        subprocess.run(['git', 'add', 'test.txt'], cwd=repo_path, check=True)
        
        print("✅ Git repository initialized and file staged")
        
        # Test 1: Default signoff (should be True)
        print("\n1. Testing execute_git_commit with default signoff...")
        result = execute_git_commit(
            message="feat: integration test with default signoff",
            repo_path=str(repo_path),
            force_execute=True
        )
        
        if result['success']:
            # Get commit message
            commit_result = subprocess.run(
                ['git', 'log', '-1', '--pretty=format:%B'],
                cwd=repo_path,
                capture_output=True,
                text=True,
                check=True
            )
            commit_message = commit_result.stdout.strip()
            
            print(f"✅ Commit successful")
            print(f"📝 Commit message:\n{commit_message}")
            
            if 'Signed-off-by:' in commit_message:
                print("✅ Signoff found in commit message!")
            else:
                print("❌ Signoff NOT found in commit message")
        else:
            print(f"❌ Commit failed: {result.get('error', 'Unknown error')}")
        
        # Test 2: Explicit signoff=False
        print("\n2. Testing execute_git_commit with signoff=False...")
        
        # Create and stage another file
        test_file2 = repo_path / 'test2.txt'
        test_file2.write_text('test content 2')
        subprocess.run(['git', 'add', 'test2.txt'], cwd=repo_path, check=True)
        
        result2 = execute_git_commit(
            message="fix: integration test without signoff",
            repo_path=str(repo_path),
            sign_off=False,
            force_execute=True
        )
        
        if result2['success']:
            # Get commit message
            commit_result2 = subprocess.run(
                ['git', 'log', '-1', '--pretty=format:%B'],
                cwd=repo_path,
                capture_output=True,
                text=True,
                check=True
            )
            commit_message2 = commit_result2.stdout.strip()
            
            print(f"✅ Commit successful")
            print(f"📝 Commit message:\n{commit_message2}")
            
            if 'Signed-off-by:' not in commit_message2:
                print("✅ No signoff found (as expected)!")
            else:
                print("❌ Unexpected signoff found in commit message")
        else:
            print(f"❌ Commit failed: {result2.get('error', 'Unknown error')}")
        
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
    finally:
        # Clean up
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
        print(f"\n🧹 Cleaned up temporary directory")
    
    print("\n" + "=" * 50)
    print("🎉 Signoff Integration Test Complete!")


if __name__ == "__main__":
    # Run manual integration test when executed directly
    run_manual_integration_test()
