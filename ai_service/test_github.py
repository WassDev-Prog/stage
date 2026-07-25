
import os
from dotenv import load_dotenv
import requests

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_REPO = os.getenv("GITHUB_REPO")
repo_owner, repo_name = GITHUB_REPO.split("/")

print(f"Testing GitHub repo: {repo_owner}/{repo_name}")
print(f"Token starts with: {GITHUB_TOKEN[:10]}...")

headers = {"Authorization": f"token {GITHUB_TOKEN}", "Accept": "application/vnd.github.v3+json"}

try:
    # Test get repo
    repo_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}"
    response = requests.get(repo_url, headers=headers)
    print(f"Repo get status code: {response.status_code}")
    repo_data = response.json()
    print(f"Default branch: {repo_data.get('default_branch')}")

    # List all branches
    branches_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/branches"
    response = requests.get(branches_url, headers=headers)
    print(f"Branches list status: {response.status_code}")
    print("Available branches:")
    for branch in response.json():
        print(f"- {branch['name']}")

except Exception as e:
    print(f"Error: {e}")

