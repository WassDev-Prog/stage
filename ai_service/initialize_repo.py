
import os
from dotenv import load_dotenv
import requests
import base64

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_REPO = os.getenv("GITHUB_REPO")
repo_owner, repo_name = GITHUB_REPO.split("/")

print(f"Initializing GitHub repo: {repo_owner}/{repo_name}")
headers = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json"
}

try:
    # Step 1: Create a blob for README
    readme_content = "# Stage\n\nCredit Management System"
    blob_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/git/blobs"
    blob_data = {
        "content": base64.b64encode(readme_content.encode("utf-8")).decode("utf-8"),
        "encoding": "base64"
    }
    blob_response = requests.post(blob_url, json=blob_data, headers=headers)
    blob_response.raise_for_status()
    blob_sha = blob_response.json()["sha"]
    print(f"Created blob: {blob_sha}")

    # Step 2: Create a tree with that blob
    tree_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/git/trees"
    tree_data = {
        "tree": [
            {
                "path": "README.md",
                "mode": "100644",
                "type": "blob",
                "sha": blob_sha
            }
        ]
    }
    tree_response = requests.post(tree_url, json=tree_data, headers=headers)
    tree_response.raise_for_status()
    tree_sha = tree_response.json()["sha"]
    print(f"Created tree: {tree_sha}")

    # Step 3: Create a commit pointing to that tree
    commit_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/git/commits"
    commit_data = {
        "message": "Initial commit",
        "tree": tree_sha
    }
    commit_response = requests.post(commit_url, json=commit_data, headers=headers)
    commit_response.raise_for_status()
    commit_sha = commit_response.json()["sha"]
    print(f"Created commit: {commit_sha}")

    # Step 4: Create main branch pointing to the commit
    ref_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/git/refs"
    ref_data = {
        "ref": "refs/heads/main",
        "sha": commit_sha
    }
    ref_response = requests.post(ref_url, json=ref_data, headers=headers)
    ref_response.raise_for_status()
    print("Created main branch!")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

