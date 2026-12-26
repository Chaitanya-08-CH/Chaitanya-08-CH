"""Scans the public repositories of this account and saves the result if it is clean.

A finding stops the program before anything is saved. The profile page then keeps its older
date, GitHub emails the owner about the failed run, and nobody is shown where to look.
"""

import json
import os
import subprocess
import sys
import tempfile
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

RESULT = Path(__file__).parent / "result.json"
OSV_CLEAN, OSV_FOUND, OSV_NO_PACKAGES = 0, 1, 128


class ScanFailed(Exception):
    """A tool did not finish, so nothing is known about the repository."""


def run(*command: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, capture_output=True, text=True, check=False)


def output_of(*command: str) -> str:
    done = run(*command)
    if done.returncode:
        raise ScanFailed(f"{command[0]} {command[1]} stopped with code {done.returncode}")
    return done.stdout


def github(path: str) -> object:
    return json.loads(output_of("gh", "api", path))


def public_repos(owner: str) -> list[str]:
    repos = github(f"users/{owner}/repos?type=owner&per_page=100&sort=pushed")
    return [
        repo["name"]
        for repo in repos
        if not (repo["private"] or repo["fork"] or repo["archived"] or repo["name"] == owner)
    ]


def count_secrets(folder: str) -> int:
    report = Path(folder).with_suffix(".secrets.json")
    done = run(
        "gitleaks", "git", "--no-banner", "--redact", "--log-opts=--all", "--exit-code=0",
        "--report-format=json", f"--report-path={report}", folder,
    )
    if done.returncode:
        raise ScanFailed("gitleaks did not finish")
    return len(json.loads(report.read_text()))


def check_packages(folder: str) -> tuple[int, int]:
    """The number of packages, and the number of known vulnerabilities in them."""
    done = run("osv-scanner", "scan", "source", "-r", "--all-packages", "--format=json", folder)
    if done.returncode == OSV_NO_PACKAGES:
        return 0, 0
    if done.returncode not in (OSV_CLEAN, OSV_FOUND):
        raise ScanFailed(f"osv-scanner stopped with code {done.returncode}")
    packages: set[tuple[str, str, str]] = set()
    vulnerabilities: set[str] = set()
    for source in json.loads(done.stdout)["results"] or []:
        for found in source["packages"]:
            package = found["package"]
            packages.add((package["ecosystem"], package["name"], package.get("version", "")))
            # Aliases of one problem are in one group.
            vulnerabilities.update(group["ids"][0] for group in found.get("groups") or [])
    if done.returncode == OSV_FOUND and not vulnerabilities:
        raise ScanFailed("osv-scanner reported a problem that this program can't read")
    return len(packages), len(vulnerabilities)


def last_test_run(owner: str, name: str) -> str | None:
    runs = github(f"repos/{owner}/{name}/actions/runs?branch=main&event=push&status=completed&per_page=1")
    return runs["workflow_runs"][0]["conclusion"] if runs["workflow_runs"] else None


def scan(owner: str, name: str) -> dict:
    with tempfile.TemporaryDirectory() as place:
        folder = f"{place}/{name}"
        output_of("git", "clone", "--quiet", f"https://github.com/{owner}/{name}", folder)
        packages, vulnerabilities = check_packages(folder)
        return {
            "name": name,
            "commits": int(output_of("git", "-C", folder, "rev-list", "--all", "--count")),
            "packages": packages,
            "tests": last_test_run(owner, name),
            "secrets": count_secrets(folder),
            "vulnerabilities": vulnerabilities,
        }


def save_if_clean(repos: list[dict], today: str, save: Callable[[str], object]) -> bool:
    if not repos or any(repo["secrets"] or repo["vulnerabilities"] for repo in repos):
        return False
    shown = [{key: repo[key] for key in ("name", "commits", "packages", "tests")} for repo in repos]
    result = {"scanned_on": today, "secrets": 0, "vulnerabilities": 0, "repos": shown}
    save(json.dumps(result, indent=2) + "\n")
    return True


def main() -> int:
    owner = os.environ["GITHUB_REPOSITORY_OWNER"]
    try:
        repos = [scan(owner, name) for name in public_repos(owner)]
    except ScanFailed as error:
        print(f"The scan did not finish: {error}.")
        return 1
    if not save_if_clean(repos, datetime.now(UTC).date().isoformat(), RESULT.write_text):
        # This log is public, so it must not say what was found or where.
        print("The scan was not clean. Run it on your own computer to see the details.")
        return 1
    print(f"Clean: {len(repos)} repositories.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
