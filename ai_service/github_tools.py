import os
import requests
import base64
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_REPO = os.getenv("GITHUB_REPO", "owner/repo")
GITHUB_API_BASE = "https://api.github.com"


def get_github_headers():
    return {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    }


def apply_code_changes_locally(code_changes):
    """Apply code changes locally (write files to disk)"""
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    for change in code_changes:
        file_path = os.path.join(project_root, change["file_path"])
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(change["content"])
    return True


def create_branch(repo_owner, repo_name, base_branch, new_branch_name):
    """Create a new branch from base branch"""
    # Get base branch SHA
    branch_url = f"{GITHUB_API_BASE}/repos/{repo_owner}/{repo_name}/branches/{base_branch}"
    response = requests.get(branch_url, headers=get_github_headers())
    response.raise_for_status()
    base_sha = response.json()["commit"]["sha"]
    
    # Create new branch
    ref_url = f"{GITHUB_API_BASE}/repos/{repo_owner}/{repo_name}/git/refs"
    ref_data = {"ref": f"refs/heads/{new_branch_name}", "sha": base_sha}
    response = requests.post(ref_url, json=ref_data, headers=get_github_headers())
    response.raise_for_status()
    return new_branch_name


def create_or_update_file(repo_owner, repo_name, branch, file_path, content, commit_message):
    """Create or update a file in the repository"""
    url = f"{GITHUB_API_BASE}/repos/{repo_owner}/{repo_name}/contents/{file_path}"
    
    # Check if file exists to get SHA
    sha = None
    try:
        get_response = requests.get(url, headers=get_github_headers(), params={"ref": branch})
        if get_response.status_code == 200:
            sha = get_response.json()["sha"]
    except:
        pass
    
    # Encode content in base64
    content_b64 = base64.b64encode(content.encode("utf-8")).decode("utf-8")
    
    data = {
        "message": commit_message,
        "content": content_b64,
        "branch": branch
    }
    if sha:
        data["sha"] = sha
    
    response = requests.put(url, json=data, headers=get_github_headers())
    response.raise_for_status()
    return response.json()


def create_pull_request(repo_owner, repo_name, title, head, base, body):
    """Create a pull request"""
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
