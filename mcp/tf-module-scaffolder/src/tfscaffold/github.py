"""Tiny GitHub REST client (stdlib only). Token comes from GITHUB_TOKEN and is never logged."""
from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request

API = "https://api.github.com"


class GitHubError(Exception):
    pass


def _req(method: str, path: str, body: dict | None = None) -> dict:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise GitHubError("GITHUB_TOKEN is not set")
    req = urllib.request.Request(
        API + path,
        method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "tf-module-scaffolder",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:500]
        raise GitHubError(f"{method} {path} -> {e.code}: {detail}") from e


def repo_exists(owner: str, name: str) -> bool:
    try:
        _req("GET", f"/repos/{owner}/{name}")
        return True
    except GitHubError as e:
        if " 404:" in str(e):
            return False
        raise


def create_repo_with_files(
    owner: str, name: str, files: dict[str, str], private: bool, description: str, open_pr: bool
) -> dict:
    if repo_exists(owner, name):
        raise GitHubError(f"repository {owner}/{name} already exists; refusing to overwrite")
    login = _req("GET", "/user")["login"]
    payload = {"name": name, "private": private, "description": description, "auto_init": True}
    created = _req("POST", "/user/repos" if owner.lower() == login.lower() else f"/orgs/{owner}/repos", payload)
    branch = created.get("default_branch", "main")
    base = _req("GET", f"/repos/{owner}/{name}/git/ref/heads/{branch}")["object"]["sha"]
    base_tree = _req("GET", f"/repos/{owner}/{name}/git/commits/{base}")["tree"]["sha"]
    tree = []
    for path, content in files.items():
        blob = _req("POST", f"/repos/{owner}/{name}/git/blobs",
                    {"content": base64.b64encode(content.encode()).decode(), "encoding": "base64"})
        tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    new_tree = _req("POST", f"/repos/{owner}/{name}/git/trees", {"base_tree": base_tree, "tree": tree})["sha"]
    commit = _req("POST", f"/repos/{owner}/{name}/git/commits",
                  {"message": "Scaffold Terraform consumer repository", "tree": new_tree, "parents": [base]})["sha"]
    result = {"repo_url": created["html_url"], "default_branch": branch}
    if open_pr:
        _req("POST", f"/repos/{owner}/{name}/git/refs", {"ref": "refs/heads/scaffold/initial", "sha": commit})
        pr = _req("POST", f"/repos/{owner}/{name}/pulls",
                  {"title": "Scaffold Terraform resources", "head": "scaffold/initial", "base": branch})
        result["pull_request_url"] = pr["html_url"]
    else:
        _req("PATCH", f"/repos/{owner}/{name}/git/refs/heads/{branch}", {"sha": commit})
    return result
