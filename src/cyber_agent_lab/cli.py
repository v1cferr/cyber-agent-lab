"""Command-line entry point.

M0 ships a single subcommand, ``info``, which prints the execution-environment
fingerprint that every future experiment run will record next to its results.
"""

from __future__ import annotations

import argparse
import json
import platform
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

from cyber_agent_lab import __version__


def git_revision(cwd: Path | None = None) -> dict[str, str | bool | None]:
    """Return the current Git commit and whether the working tree is dirty.

    Both values are ``None`` outside a Git checkout or when Git is missing, so
    callers never have to handle an exception for a non-essential field.
    """
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=cwd,
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        ).stdout.strip()
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=cwd,
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        ).stdout
    except (OSError, subprocess.SubprocessError):
        return {"commit": None, "dirty": None}
    return {"commit": commit, "dirty": bool(status.strip())}


def environment_info(cwd: Path | None = None) -> dict[str, object]:
    """Collect the reproducibility fingerprint of the current environment."""
    return {
        "package_version": __version__,
        "python": {
            "version": platform.python_version(),
            "implementation": platform.python_implementation(),
            "executable": sys.executable,
        },
        "platform": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
        },
        "git": git_revision(cwd),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cyber-agent-lab",
        description="Local-first cybersecurity research lab for LLMs and AI agents.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subcommands = parser.add_subparsers(dest="command", required=True)
    subcommands.add_parser("info", help="print the execution-environment fingerprint as JSON")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "info":
        print(json.dumps(environment_info(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
