#!/usr/bin/env python3
"""
GitHub Operations Sub-Agent
A specialized agent for handling all GitHub operations with security and best practices.
"""

import os
import sys
import subprocess
import json
import re
from typing import Dict, List, Optional, Tuple
from pathlib import Path


class GitHubAgent:
    """Elite GitHub operations specialist agent."""
    
    def __init__(self):
        self.github_token = os.environ.get('GITHUB_TOKEN')
        self.ssh_key_path = Path.home() / '.ssh' / 'id_ed25519'
        self.current_repo = None
        self.authenticated = False
        
    def print_status(self, icon: str, message: str):
        """Print formatted status messages."""
        icons = {
            'analyzing': '🔍',
            'verified': '✅',
            'executing': '🚀',
            'warning': '⚠️',
            'error': '❌',
            'success': '✨',
            'info': 'ℹ️'
        }
        print(f"\n{icons.get(icon, icon)} **{message}**")
        
    def run_command(self, cmd: List[str], check: bool = True) -> Tuple[int, str, str]:
        """Run a command and return exit code, stdout, and stderr."""
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=check
            )
            return result.returncode, result.stdout, result.stderr
        except subprocess.CalledProcessError as e:
            return e.returncode, e.stdout, e.stderr
            
    def check_authentication(self) -> bool:
        """Check GitHub authentication status."""
        self.print_status('analyzing', 'Checking GitHub authentication...')
        
        # Check SSH first
        code, stdout, stderr = self.run_command(['ssh', '-T', 'git@github.com'], check=False)
        if 'successfully authenticated' in stderr:
            self.print_status('verified', 'SSH authentication successful')
            self.authenticated = True
            return True
            
        # Check GitHub CLI
        code, stdout, stderr = self.run_command(['gh', 'auth', 'status'], check=False)
        if code == 0:
            self.print_status('verified', 'GitHub CLI authentication successful')
            self.authenticated = True
            return True
            
        # Check token
        if self.github_token:
            self.print_status('info', 'GitHub token found in environment')
            self.authenticated = True
            return True
            
        self.print_status('error', 'No authentication method found')
        return False
        
    def get_current_repo(self) -> Optional[str]:
        """Get the current repository name from git remote."""
        code, stdout, stderr = self.run_command(['git', 'remote', 'get-url', 'origin'], check=False)
        if code == 0:
            # Extract owner/repo from URL
            url = stdout.strip()
            match = re.search(r'github\.com[:/]([^/]+)/([^.]+)', url)
            if match:
                return f"{match.group(1)}/{match.group(2)}"
        return None
        
    def create_repository(self, repo_name: str, description: str, public: bool = True) -> bool:
        """Create a new GitHub repository."""
        self.print_status('executing', f'Creating repository: {repo_name}')
        
        cmd = [
            'gh', 'repo', 'create', repo_name,
            '--description', description,
            '--public' if public else '--private',
            '--source', '.',
            '--remote', 'origin',
            '--push'
        ]
        
        code, stdout, stderr = self.run_command(cmd, check=False)
        
        if code == 0:
            self.print_status('success', f'Repository created successfully!')
            print(f"\n📍 Repository URL: https://github.com/{repo_name}")
            return True
        else:
            self.print_status('error', 'Failed to create repository')
            print(f"Error details: {stderr}")
            return False
            
    def push_to_github(self, branch: str = 'main', force: bool = False) -> bool:
        """Push current repository to GitHub."""
        self.print_status('analyzing', 'Checking repository state...')
        
        # Check if we have commits
        code, stdout, stderr = self.run_command(['git', 'log', '--oneline', '-1'], check=False)
        if code != 0:
            self.print_status('error', 'No commits found in repository')
            return False
            
        # Fetch latest
        self.print_status('executing', 'Fetching latest from remote...')
        self.run_command(['git', 'fetch', 'origin'], check=False)
        
        # Push
        push_cmd = ['git', 'push', '-u', 'origin', branch]
        if force:
            push_cmd.insert(2, '--force-with-lease')
            
        self.print_status('executing', f'Pushing to {branch}...')
        code, stdout, stderr = self.run_command(push_cmd, check=False)
        
        if code == 0:
            self.print_status('success', 'Push completed successfully!')
            return True
        else:
            self.print_status('error', 'Push failed')
            print(f"Error details: {stderr}")
            
            # Provide solutions
            if 'non-fast-forward' in stderr:
                print("\n💡 **Solution**: Your branch is behind. Try:")
                print("   1. `git pull origin main --rebase` to update your branch")
                print("   2. Resolve any conflicts if they occur")
                print("   3. Push again")
            elif 'authentication' in stderr.lower():
                print("\n💡 **Solution**: Authentication issue. Try:")
                print("   1. Check your authentication: `gh auth status`")
                print("   2. Re-authenticate: `gh auth login`")
                
            return False
            
    def setup_repository(self, username: str, repo_name: str, token: Optional[str] = None) -> bool:
        """Complete repository setup and push."""
        self.print_status('info', f'Setting up repository for {username}/{repo_name}')
        
        # Remove existing remote
        self.run_command(['git', 'remote', 'remove', 'origin'], check=False)
        
        # Add new remote
        if token:
            remote_url = f"https://{token}@github.com/{username}/{repo_name}.git"
        else:
            remote_url = f"https://github.com/{username}/{repo_name}.git"
            
        code, stdout, stderr = self.run_command(['git', 'remote', 'add', 'origin', remote_url])
        if code == 0:
            self.print_status('verified', 'Remote added successfully')
            
            # Try to push
            return self.push_to_github()
        else:
            self.print_status('error', 'Failed to add remote')
            return False
            
    def interactive_setup(self):
        """Interactive setup wizard."""
        print("\n🚀 **GitHub Repository Setup Wizard**\n")
        
        # Check authentication
        if not self.check_authentication():
            print("\n⚡ **Let's set up authentication first!**")
            print("\nYou have several options:")
            print("1. GitHub CLI (recommended): `gh auth login`")
            print("2. SSH Key: `ssh-keygen -t ed25519 -C 'your-email@example.com'`")
            print("3. Personal Access Token: Set GITHUB_TOKEN environment variable")
            return
            
        # Get repository info
        repo_path = self.get_current_repo()
        if repo_path:
            print(f"\n📂 Current repository detected: {repo_path}")
        
        # Get user input
        username = input("\n👤 Enter your GitHub username: ").strip()
        repo_name = input("📦 Enter repository name (e.g., recontactical-web): ").strip()
        description = input("📝 Enter repository description: ").strip()
        visibility = input("🔒 Make repository public? (y/n): ").strip().lower()
        
        is_public = visibility == 'y'
        
        # Confirm
        print(f"\n📋 **Summary:**")
        print(f"   Username: {username}")
        print(f"   Repository: {repo_name}")
        print(f"   Description: {description}")
        print(f"   Visibility: {'Public' if is_public else 'Private'}")
        
        confirm = input("\n✅ Proceed with repository creation? (y/n): ").strip().lower()
        if confirm != 'y':
            print("❌ Operation cancelled")
            return
            
        # Create and push
        full_repo_name = f"{username}/{repo_name}"
        if self.create_repository(full_repo_name, description, is_public):
            print(f"\n🎉 **Success!** Your repository is now available at:")
            print(f"   https://github.com/{full_repo_name}")
            print(f"\n📚 **Next steps:**")
            print(f"   1. View your repository: `gh repo view {full_repo_name} --web`")
            print(f"   2. Clone locally: `git clone https://github.com/{full_repo_name}.git`")
            print(f"   3. Set up CI/CD: Create `.github/workflows/` directory")


def main():
    """Main entry point."""
    agent = GitHubAgent()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        if command == 'setup':
            agent.interactive_setup()
        elif command == 'push':
            agent.push_to_github()
        elif command == 'auth':
            agent.check_authentication()
        else:
            print(f"Unknown command: {command}")
            print("Available commands: setup, push, auth")
    else:
        # Default to interactive setup
        agent.interactive_setup()


if __name__ == '__main__':
    main()