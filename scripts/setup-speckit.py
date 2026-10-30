# /// script
# requires-python = ">=3.11"
# dependencies = ["specify-cli==1.2.2"]
# ///
"""Install or verify this repository's Spec Kit integrations.

Run with: uv run scripts/setup-speckit.py [--check] [--include-global]
"""

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from collections import defaultdict
from importlib.metadata import version
from pathlib import Path
from unittest.mock import patch

from specify_cli.integrations import INTEGRATION_REGISTRY
from specify_cli.integrations.manifest import IntegrationManifest

PROJECT = Path(__file__).resolve().parents[1] / "src"
SHARED_AGENTS = {"agy", "codex", "docker-agent", "muse", "zed"}


def run_cli(*args: str) -> subprocess.CompletedProcess:
    result = subprocess.run(
        [sys.executable, "-c", "from specify_cli import main; main()", *args],
        cwd=PROJECT,
        capture_output=True,
        text=True,
    )
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    return result


def shared_skill_owners() -> dict[str, list[IntegrationManifest]]:
    owners = defaultdict(list)
    for path in (PROJECT / ".specify/integrations").glob("*.manifest.json"):
        manifest = IntegrationManifest.load(path.stem.removesuffix(".manifest"), PROJECT)
        for relative in manifest.files:
            owners[relative].append(manifest)
    shared = {relative: manifests for relative, manifests in owners.items() if len(manifests) > 1}
    for relative, manifests in shared.items():
        keys = {manifest.key for manifest in manifests}
        if not relative.startswith(".agents/skills/speckit-") or not keys <= SHARED_AGENTS:
            raise RuntimeError(f"Unexpected file overlap: {relative}: {sorted(keys)}")
    return shared


def record_shared_skills() -> None:
    """Preserve common skills when any one of their integrations is removed."""
    changed = {}
    for relative, manifests in shared_skill_owners().items():
        digest = hashlib.sha256((PROJECT / relative).read_bytes()).hexdigest()
        for manifest in manifests:
            if manifest.files[relative] != digest or manifest.ownership_modes[relative] != "shared":
                manifest.record_existing(relative, ownership="shared")
                changed[manifest.key] = manifest
    for manifest in changed.values():
        manifest.save()


def verify(include_global: bool) -> None:
    state = json.loads((PROJECT / ".specify/integration.json").read_text())
    installed = set(state["installed_integrations"])
    required = set(INTEGRATION_REGISTRY) - (set() if include_global else {"hermes"})
    if missing := required - installed:
        raise RuntimeError(f"Missing integrations: {', '.join(sorted(missing))}")
    for key in installed | {"speckit"}:
        if not (PROJECT / f".specify/integrations/{key}.manifest.json").is_file():
            raise RuntimeError(f"Missing manifest: {key}")

    for path in (PROJECT / ".specify/integrations").glob("*.manifest.json"):
        manifest = json.loads(path.read_text())
        for relative, digest in manifest["files"].items():
            file = PROJECT / relative
            if not file.resolve().is_relative_to(PROJECT.resolve()):
                raise RuntimeError(f"Manifest path escapes src/: {relative}")
            if not file.is_file() or hashlib.sha256(file.read_bytes()).hexdigest() != digest:
                raise RuntimeError(f"Missing or modified managed file: {relative}")

    shared = shared_skill_owners()
    for relative, manifests in shared.items():
        if any(manifest.ownership_modes[relative] != "shared" for manifest in manifests):
            raise RuntimeError(f"Unprotected shared skill: {relative}")

    if include_global:
        from specify_cli.integrations.hermes import HermesIntegration

        directory = HermesIntegration._hermes_home_skills_dir()
        expected = {f"speckit-{template.stem}" for template in INTEGRATION_REGISTRY["hermes"].list_command_templates()}
        for name in expected:
            if not (directory / name / "SKILL.md").is_file():
                raise RuntimeError(f"Missing Hermes global skill: {name}; rerun with --include-global")

    print(f"Verified {len(required)} integrations, managed file hashes, and {len(shared)} shared skills.")
    print("Upstream integration status reports unsafe-multi-install and shared-file collisions for this all-agent setup.")


def install_hermes(installed: set[str]) -> None:
    from specify_cli.integrations.hermes import HermesIntegration

    # Hermes does not hash-track its global skills; compare the generated
    # content before allowing its installer to overwrite an existing skill.
    destination = HermesIntegration._hermes_home_skills_dir()
    missing = False
    with tempfile.TemporaryDirectory(prefix="agentforge-hermes-") as temporary:
        preview = Path(temporary)
        manifest = IntegrationManifest("hermes", preview)
        with patch.object(HermesIntegration, "_hermes_home_skills_dir", return_value=preview / "skills"):
            INTEGRATION_REGISTRY["hermes"].setup(preview, manifest, script_type="sh")
        for source in (preview / "skills").glob("*/SKILL.md"):
            target = destination / source.parent.name / "SKILL.md"
            missing |= not target.exists()
            if target.exists() and target.read_bytes() != source.read_bytes():
                raise RuntimeError(f"Review existing Hermes skill before replacing it: {target}")
    if "hermes" in installed:
        if not missing:
            return
        # Restore missing per-user skills after cloning without invoking
        # Hermes teardown, which removes every global speckit-* directory.
        manifest = IntegrationManifest.load("hermes", PROJECT)
        INTEGRATION_REGISTRY["hermes"].setup(PROJECT, manifest, script_type="sh")
        manifest.save()
    else:
        run_cli("integration", "install", "hermes", "--script", "sh", "--force")
    print("Installed Hermes global skills", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify without changing files")
    parser.add_argument("--include-global", action="store_true", help="Also install/verify Hermes skills in ~/.hermes/skills")
    args = parser.parse_args()
    if version("specify-cli") != "1.2.2":
        raise RuntimeError("Run with uv run scripts/setup-speckit.py to use Spec Kit 1.2.2")
    if args.check:
        verify(args.include_global)
        return

    state = json.loads((PROJECT / ".specify/integration.json").read_text())
    installed = set(state["installed_integrations"])
    # Check existing hashes before a new integration can overwrite a user's edits.
    for path in (PROJECT / ".specify/integrations").glob("*.manifest.json"):
        for relative, digest in json.loads(path.read_text())["files"].items():
            if hashlib.sha256((PROJECT / relative).read_bytes()).hexdigest() != digest:
                raise RuntimeError(f"Review modified managed file before setup: {relative}")

    added_shared = False
    keys = sorted(set(INTEGRATION_REGISTRY) - {"hermes", "codex"}) + ["codex"]
    for key in keys:
        if key in installed:
            continue
        command = ["integration", "install", key, "--script", "sh", "--force"]
        if key == "generic":
            command.append("--integration-options=--commands-dir .specify/commands")
        run_cli(*command)
        added_shared |= key in SHARED_AGENTS
        print(f"Installed {key}", flush=True)

    if added_shared and "codex" in installed:
        run_cli("integration", "upgrade", "codex", "--force")
    record_shared_skills()

    if args.include_global:
        install_hermes(installed)
    verify(args.include_global)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(str(error))
