"""FastMCP server exposing module discovery, validation, preview and repo creation tools."""
from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from . import catalog, github, render
from .validate import validate_config

mcp = FastMCP("tf-module-scaffolder")


def _spec(module: str, version: str) -> catalog.ModuleSpec:
    return catalog.load_spec(module, version)


@mcp.tool()
def list_modules() -> dict:
    """List supported Terraform core modules with their published tags."""
    out = {}
    for name, meta in catalog.MODULES.items():
        try:
            tags = catalog.list_tags(name)
        except catalog.CatalogError as e:
            tags = [f"error: {e}"]
        out[name] = {"repo": meta["repo"], "description": meta["description"], "tags": tags}
    return out


@mcp.tool()
def get_module_spec(module: str, version: str) -> dict:
    """Inputs (type, required, default, validation messages), outputs and submodules of a module at a pinned tag.

    Use this to learn every piece of information needed before calling validate_config.
    """
    return _spec(module, version).to_dict()


@mcp.tool()
def get_example(module: str, version: str) -> dict:
    """Example usages shipped in the module's examples/ directory."""
    return catalog.read_examples(module, version)


@mcp.tool()
def validate_config_tool(module: str, version: str, config: dict[str, Any]) -> dict:
    """Validate a request. config = {team, env, project_id, region?, state_bucket?, state_prefix?,
    resources: {"dataset": [{dataset_id, location?, access?: [{"READ": ["group@x.com"]}], ...}]}}."""
    errors = validate_config(_spec(module, version), config)
    return {"valid": not errors, "errors": errors, "warnings": render.warnings(config)}


@mcp.tool()
def preview_repo(module: str, version: str, config: dict[str, Any]) -> dict:
    """Dry run: validate and return the repo name and every generated file (nothing is created)."""
    spec = _spec(module, version)
    errors = validate_config(spec, config)
    if errors:
        return {"valid": False, "errors": errors}
    return {
        "valid": True,
        "repo_name": render.repo_name(config["team"], config["env"], module),
        "warnings": render.warnings(config),
        "files": render.render_repo(spec, config),
    }


@mcp.tool()
def create_repo(
    module: str,
    version: str,
    config: dict[str, Any],
    owner: str,
    confirm: bool = False,
    private: bool = True,
    open_pr: bool = False,
) -> dict:
    """Create the GitHub repo (tf-<team>-<module>-<env>) with the rendered Terraform. Requires
    confirm=true (call preview_repo first and show the user) and GITHUB_TOKEN in the server env."""
    if not confirm:
        return {"created": False, "error": "confirm must be true; run preview_repo and get user approval first"}
    spec = _spec(module, version)
    errors = validate_config(spec, config)
    if errors:
        return {"created": False, "errors": errors}
    name = render.repo_name(config["team"], config["env"], module)
    try:
        res = github.create_repo_with_files(
            owner, name, render.render_repo(spec, config), private,
            f"Terraform {module} resources for {config['team']}/{config['env']} (module {version})", open_pr,
        )
    except github.GitHubError as e:
        return {"created": False, "error": str(e)}
    return {"created": True, "repo_name": name, **res, "warnings": render.warnings(config)}


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
