import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from langchain.tools import tool

@tool
def get_github_repo_pull_requests(owner: str, repo: str) -> dict:
    """Get the list of pull requests for a GitHub repository
    
    Args:
        owner: Owner of the repo
        repo: Name of the repo
    """
    owner = quote(owner.strip(), safe="")
    repo_name = quote(repo.strip(), safe="")
    url = f"https://api.github.com/repos/{owner}/{repo_name}/pulls?state=open&per_page=10"

    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "github-mentor",
        "X-GitHub-Api-Version": "2026-03-10",
    }
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = Request(url, headers=headers)
    try:
        with urlopen(request, timeout=10) as response:
            pull_requests = json.loads(response.read().decode("utf-8"))
            return {"pull_requests": pull_requests}
    except HTTPError as error:
        return {
            "error": error.reason,
            "status": error.code,
            "message": error.read().decode("utf-8", errors="replace"),
        }
    except URLError as error:
        return {"error": str(error.reason)}
    
@tool
def get_pull_request_files(owner: str, repo: str, pr_number: int) -> dict:
    """Get the list of files changed and their code patches in a specific pull request
    
    Args:
        owner: Owner of the repo
        repo: Name of the repo
        pr_number: The number of the pull request
    """
    owner = quote(owner.strip(), safe="")
    repo_name = quote(repo.strip(), safe="")
    url = f"https://api.github.com/repos/{owner}/{repo_name}/pulls/{pr_number}/files"

    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "github-mentor",
        "X-GitHub-Api-Version": "2026-03-10",
    }
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = Request(url, headers=headers)
    try:
        with urlopen(request, timeout=10) as response:
            files_data = json.loads(response.read().decode("utf-8"))
            
            # מיפוי פנימי לחסכון בטוקנים: לוקחים רק מה שהסוכן באמת צריך
            mapped_files = []
            for file in files_data:
                mapped_files.append({
                    "filename": file.get("filename"),
                    "status": file.get("status"), # added, modified, removed
                    "patch": file.get("patch")    # שינויי הקוד בפועל
                })
            return {"files": mapped_files}
            
    except HTTPError as error:
        return {
            "error": error.reason,
            "status": error.code,
            "message": error.read().decode("utf-8", errors="replace"),
        }
    except URLError as error:
        return {"error": str(error.reason)}    
