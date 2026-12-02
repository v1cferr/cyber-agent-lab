import json
import subprocess
from pathlib import Path

import pytest

from cyber_agent_lab import __version__, cli


def test_version_flag_prints_package_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exit_info:
        cli.main(["--version"])
    assert exit_info.value.code == 0
    assert __version__ in capsys.readouterr().out


def test_command_is_required() -> None:
    with pytest.raises(SystemExit) as exit_info:
        cli.main([])
    assert exit_info.value.code == 2


def test_info_prints_valid_json(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["info"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["package_version"] == __version__
    assert set(payload) == {"package_version", "python", "platform", "git"}


def test_git_revision_outside_repository_returns_nones(tmp_path: Path) -> None:
    assert cli.git_revision(tmp_path) == {"commit": None, "dirty": None}


def test_git_revision_reports_commit_and_dirty_state(tmp_path: Path) -> None:
    def git(*args: str) -> None:
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)

    git("init", "--quiet")
    # Explicit identity and no signing: the test must not depend on the
    # developer's global Git configuration.
    git(
        "-c", "user.name=test",
        "-c", "user.email=test@example.invalid",
        "-c", "commit.gpgsign=false",
        "commit", "--quiet", "--allow-empty", "-m", "init",
    )  # fmt: skip

    clean = cli.git_revision(tmp_path)
    assert isinstance(clean["commit"], str) and len(clean["commit"]) == 40
    assert clean["dirty"] is False

    (tmp_path / "untracked.txt").write_text("x")
    assert cli.git_revision(tmp_path)["dirty"] is True
