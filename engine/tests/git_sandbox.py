"""A throwaway git world for testing `.github/scripts/refresh-git.sh` (SLICE-004, ADR-0004).

`make_sandbox(tmp_path)` builds, under `tmp_path`, a bare repository `origin` and a clone `work` on
branch `main` with one commit. Every git command runs with a private `HOME`, no global or system
configuration and fixed author and committer names, so no user setting is read and nothing reaches the
network: `origin` is a folder on disk.
"""

from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / ".github" / "scripts" / "refresh-git.sh"
SANDBOX_NAME = "Sandbox Person"
SANDBOX_EMAIL = "sandbox@example.invalid"


@dataclass(frozen=True)
class Sandbox:
    """A bare `origin` and the clone `work` of it, with the environment every command runs under."""

    root: Path
    origin: Path
    work: Path
    env: dict[str, str]

    def git(self, *args: str, cwd: Path | None = None, extra_env: dict[str, str] | None = None) -> str:
        """Run git (in `work` unless `cwd` is given) and return its stdout, stripped; a failure raises."""
        result = subprocess.run(  # noqa: S603
            ["git", *args],  # noqa: S607
            cwd=cwd or self.work,
            env={**self.env, **(extra_env or {})},
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()

    def run_script(
        self,
        *args: str,
        cwd: Path | None = None,
        env: dict[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        """Run `bash .github/scripts/refresh-git.sh <args>` in `work` (or `cwd`) and return the result."""
        return subprocess.run(  # noqa: S603
            ["bash", str(SCRIPT), *args],  # noqa: S607
            cwd=cwd or self.work,
            env={**self.env, **(env or {})},
            capture_output=True,
            text=True,
            check=False,
        )

    def clone(self, name: str) -> Path:
        """A fresh clone of `origin` called `name`, as the workflow's checkout would be."""
        target = self.root / name
        self.git("clone", "--quiet", str(self.origin), str(target), cwd=self.root)
        return target

    def origin_rev(self, ref: str) -> str | None:
        """The commit `ref` points at in `origin`, or None when it does not exist."""
        try:
            return self.git("rev-parse", "--verify", "--quiet", ref, cwd=self.origin)
        except subprocess.CalledProcessError:
            return None

    def origin_refs(self) -> str:
        """Every ref in `origin` with its commit, so two readings can be compared."""
        return self.git("for-each-ref", "--format=%(refname) %(objectname)", cwd=self.origin)

    def origin_parents(self, ref: str) -> list[str]:
        """The parent commits of the commit `ref` points at in `origin`."""
        return self.git("rev-list", "--parents", "-n", "1", ref, cwd=self.origin).split()[1:]

    def origin_commit_count(self, ref: str) -> int:
        """How many commits are reachable from `ref` in `origin`."""
        return int(self.git("rev-list", "--count", ref, cwd=self.origin))

    def origin_files(self, ref: str) -> list[str]:
        """Every file path in the tree of `ref` in `origin`, sorted."""
        listing = self.git("ls-tree", "-r", "--name-only", ref, cwd=self.origin)
        return sorted(listing.splitlines())

    def origin_bytes(self, ref: str, path: str) -> bytes:
        """The exact bytes of `path` at `ref` in `origin`."""
        result = subprocess.run(  # noqa: S603
            ["git", "show", f"{ref}:{path}"],  # noqa: S607
            cwd=self.origin,
            env=self.env,
            capture_output=True,
            check=True,
        )
        return result.stdout

    def origin_changed_files(self, ref: str) -> list[str]:
        """The paths the commit `ref` points at changed against its parent in `origin`."""
        listing = self.git("diff", "--name-only", f"{ref}~1", ref, cwd=self.origin)
        return sorted(listing.splitlines())

    def origin_author(self, ref: str) -> str:
        """The author and committer names of the commit `ref` points at in `origin`."""
        return self.git("log", "-1", "--format=%an|%cn", ref, cwd=self.origin)

    def work_snapshot(self) -> dict[str, str]:
        """HEAD, branch, index and status of `work`, so a test can show a script left them alone."""
        return {
            "head": self.git("rev-parse", "HEAD"),
            "branch": self.git("symbolic-ref", "HEAD"),
            "index": self.git("ls-files", "--stage"),
            "status": self.git("status", "--porcelain"),
        }


def make_sandbox(tmp_path: Path, committed_at: datetime | None = None) -> Sandbox:
    """Make `origin` and `work` under `tmp_path`; the one commit on `main` is dated `committed_at`."""
    home = tmp_path / "home"
    home.mkdir()
    env = {
        "PATH": os.environ.get("PATH", ""),
        "HOME": str(home),
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_AUTHOR_NAME": SANDBOX_NAME,
        "GIT_AUTHOR_EMAIL": SANDBOX_EMAIL,
        "GIT_COMMITTER_NAME": SANDBOX_NAME,
        "GIT_COMMITTER_EMAIL": SANDBOX_EMAIL,
        "GIT_TERMINAL_PROMPT": "0",
    }
    origin = tmp_path / "origin.git"
    work = tmp_path / "work"
    work.mkdir()
    sandbox = Sandbox(root=tmp_path, origin=origin, work=work, env=env)
    sandbox.git("init", "--quiet", "--bare", "--initial-branch=main", str(origin), cwd=tmp_path)
    sandbox.git("init", "--quiet", "--initial-branch=main")
    sandbox.git("remote", "add", "origin", str(origin))
    (work / "README.md").write_text("A sandbox project.\n", encoding="utf-8")
    sandbox.git("add", "README.md")
    dates: dict[str, str] = {}
    if committed_at is not None:
        stamp = f"{int(committed_at.timestamp())} +0000"
        dates = {"GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp}
    sandbox.git("commit", "--quiet", "--message", "First commit", extra_env=dates)
    sandbox.git("push", "--quiet", "origin", "main")
    return sandbox
