import os
import subprocess
import requests
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_REPO = os.getenv("GITHUB_REPO", "owner/repo")
GITHUB_API_BASE = "https://api.github.com"
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def get_github_headers():
    return {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    }


def run_git(args, cwd=None):
    """Run a git command in the project root"""
    working_dir = cwd if cwd else PROJECT_ROOT
    result = subprocess.run(
        ["git"] + args,
        cwd=working_dir,
        capture_output=True,
        text=True,
        encoding="utf-8"
    )
    if result.returncode != 0:
        print(f"Git command failed: git {' '.join(args)}")
        print(f"STDOUT: {result.stdout}")
        print(f"STDERR: {result.stderr}")
        raise Exception(f"Git error: {result.stderr.strip() or result.stdout.strip()}")
    return result.stdout.strip()


def apply_code_changes_locally(code_changes):
    """Apply code changes locally (write files to disk)"""
    for change in code_changes:
        file_path = os.path.join(PROJECT_ROOT, change["file_path"])
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(change["content"])
    return True


def create_branch(repo_owner, repo_name, base_branch, new_branch_name):
    """Create a new branch from base branch using git CLI"""
    # Make sure we're up to date
    run_git(["fetch", "origin"])
    # Checkout the new branch from origin/base_branch
    run_git(["checkout", "-B", new_branch_name, f"origin/{base_branch}"])
    return new_branch_name


def create_or_update_file(repo_owner, repo_name, branch, file_path, content, commit_message):
    """Stage a single file change (no commit yet) using git CLI"""
    # Make sure we're on the right branch
    current_branch = run_git(["rev-parse", "--abbrev-ref", "HEAD"])
    if current_branch != branch:
        run_git(["checkout", branch])
    
    abs_path = os.path.join(PROJECT_ROOT, file_path)
    # Stage the file
    run_git(["add", file_path])
    return True


def commit_all_changes(branch, commit_message):
    """Commit all staged changes with a single commit message"""
    current_branch = run_git(["rev-parse", "--abbrev-ref", "HEAD"])
    if current_branch != branch:
        run_git(["checkout", branch])
    
    status = run_git(["status", "--porcelain", "--untracked-files=no"])
    if status:
        run_git(["commit", "-m", commit_message])
    return True


def push_branch_to_origin(branch_name):
    """Push the branch to origin remote"""
    run_git(["push", "-u", "origin", branch_name])
    return True


def create_pull_request(repo_owner, repo_name, title, head, base, body):
    """Create a pull request using GitHub API"""
    # First ensure branch is pushed
    push_branch_to_origin(head)
    
    url = f"{GITHUB_API_BASE}/repos/{repo_owner}/{repo_name}/pulls"
    data = {
        "title": title,
        "head": head,
        "base": base,
        "body": body
    }
    response = requests.post(url, json=data, headers=get_github_headers())
    response.raise_for_status()
    return response.json()["html_url"]
