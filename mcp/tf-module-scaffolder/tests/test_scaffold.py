import shutil
import subprocess
from pathlib import Path

import pytest

from tfscaffold import catalog, render
from tfscaffold.validate import validate_config

FIX = Path(__file__).parent / "fixtures" / "bigquery"


@pytest.fixture(autouse=True)
def local_module(monkeypatch):
    monkeypatch.setenv("TFSCAFFOLD_LOCAL_BIGQUERY", str(FIX))


@pytest.fixture
def spec():
    return catalog.load_spec("bigquery", "v1.1.0")


def good():
    return {
        "team": "data",
        "env": "dev",
        "project_id": "my-proj-123",
        "state_bucket": "my-tfstate",
        "resources": {
            "dataset": [
                {
                    "dataset_id": "sales",
                    "location": "EU",
                    "labels": {"team": "data"},
                    "access": [{"READ": ["readers@example.com"], "WRITE": ["sa@p.iam.gserviceaccount.com"]}],
                    "deletion_policy": "PREVENT",
                }
            ]
        },
    }


def test_spec_parsed(spec):
    v = {x.name: x for x in spec.submodules["dataset"].variables}
    assert v["dataset_id"].required and not v["location"].required
    assert v["access"].type == "list(map(list(string)))"
    assert v["deletion_policy"].validations
    assert "dataset_id" in {o.name for o in spec.submodules["dataset"].outputs}
    assert spec.source("dataset").endswith("//modules/dataset?ref=v1.1.0")


def test_valid(spec):
    assert validate_config(spec, good()) == []


def test_remote_checkout_rejects_unpublished_ref(monkeypatch, tmp_path):
    monkeypatch.delenv("TFSCAFFOLD_LOCAL_BIGQUERY")
    monkeypatch.setattr(catalog, "CACHE_DIR", tmp_path)
    monkeypatch.setattr(catalog, "list_tags", lambda module: ["v1.1.0"])

    with pytest.raises(catalog.CatalogError, match="not a published tag"):
        catalog._checkout("bigquery", "main")


def test_remote_checkout_allows_published_tag(monkeypatch, tmp_path):
    monkeypatch.delenv("TFSCAFFOLD_LOCAL_BIGQUERY")
    monkeypatch.setattr(catalog, "CACHE_DIR", tmp_path)
    monkeypatch.setattr(catalog, "list_tags", lambda module: ["v1.1.0"])

    def clone_fixture(*args, cwd=None):
        shutil.copytree(FIX, Path(args[-1]))
        return ""

    monkeypatch.setattr(catalog, "_git", clone_fixture)

    assert catalog._checkout("bigquery", "v1.1.0").is_dir()


@pytest.mark.parametrize(
    "mutate,fragment",
    [
        (lambda c: c["resources"]["dataset"][0].pop("dataset_id"), "dataset_id: required"),
        (lambda c: c["resources"]["dataset"][0].update(access=[{"READ": ["user:bob@example.com"]}]), "Group or Service Account"),
        (lambda c: c["resources"]["dataset"][0].update(access=[{"OWNER": ["g@example.com"]}]), "unknown role key"),
        (lambda c: c["resources"]["dataset"][0].update(delete_contents_on_destroy=True), "conflict"),
        (lambda c: c["resources"]["dataset"][0].update(bogus=1), "unknown variable"),
        (lambda c: c["resources"]["dataset"][0].update(labels={"A": "x"}), "labels"),
        (lambda c: c.update(team="Bad Team"), "team"),
        (lambda c: c["resources"].update(table=[{}]), "unknown submodule"),
    ],
)
def test_invalid(spec, mutate, fragment):
    c = good()
    mutate(c)
    assert any(fragment in e for e in validate_config(spec, c))


def test_render(spec):
    files = render.render_repo(spec, good())
    workflow = files[".github/workflows/terraform.yml"]
    assert render.repo_name("data", "dev", "bigquery") == "tf-data-bigquery-dev"
    assert 'ref=v1.1.0"' in files["main.tf"]
    assert 'bucket = "my-tfstate"' in files["backend.tf"]
    assert "var.project_id" in files["main.tf"]
    assert "my-proj-123" in files["terraform.tfvars"]
    assert "GITHUB_TOKEN" not in "".join(files.values())
    assert {".github/workflows/terraform.yml", "README.md", ".gitignore"} <= set(files)
    validate_workflow, plan_workflow = workflow.split("  plan:", 1)
    assert "id-token: write" not in validate_workflow
    assert "if: github.event_name == 'push'" in plan_workflow
    assert "id-token: write" in plan_workflow


@pytest.mark.skipif(shutil.which("terraform") is None, reason="terraform not installed")
def test_rendered_is_fmt_clean(spec, tmp_path):
    for name, content in render.render_repo(spec, good()).items():
        if name.endswith((".tf", ".tfvars")):
            (tmp_path / name).write_text(content)
    r = subprocess.run(["terraform", "fmt", "-check", "-diff", str(tmp_path)], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
