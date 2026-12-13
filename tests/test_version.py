import subprocess
from datetime import datetime, timezone
from types import SimpleNamespace

from app import version


def test_read_version_prefers_env_and_falls_back_to_file(monkeypatch, tmp_path):
    version_file = tmp_path / "VERSION"
    version_file.write_text("1.0.0\n", encoding="utf-8")

    monkeypatch.setenv("BOT_VERSION", "2.4.0")
    assert version.read_version(version_file) == "2.4.0"

    monkeypatch.setenv("BOT_VERSION", "unknown")
    assert version.read_version(version_file) == "1.0.0"

    monkeypatch.delenv("BOT_VERSION", raising=False)
    assert version.read_version(version_file) == "1.0.0"

    assert version.read_version(tmp_path / "MISSING_VERSION") == "unknown"


def test_read_commit_sha_uses_env_and_truncates(monkeypatch, tmp_path):
    monkeypatch.setenv("BOT_COMMIT_SHA", "  abcdef1234567890  ")

    assert version.read_commit_sha(tmp_path) == "abcdef1"


def test_read_commit_sha_ignores_unknown_and_falls_back_to_git(monkeypatch, tmp_path):
    calls = []

    def fake_run(cmd, **kwargs):
        calls.append((cmd, kwargs))
        return SimpleNamespace(stdout="1234567\n")

    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.setenv("BOT_COMMIT_SHA", "unknown")

    assert version.read_commit_sha(tmp_path) == "1234567"
    assert len(calls) == 1
    assert calls[0][0] == ["git", "rev-parse", "--short=7", "HEAD"]
    assert calls[0][1]["cwd"] == tmp_path


def test_read_commit_sha_returns_unknown_when_git_unavailable(monkeypatch, tmp_path):
    def fake_run(*_args, **_kwargs):
        raise FileNotFoundError("git not found")

    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.delenv("BOT_COMMIT_SHA", raising=False)

    assert version.read_commit_sha(tmp_path) == "unknown"


def test_get_build_info_parses_utc_iso_timestamp_for_discord(monkeypatch, tmp_path):
    version_file = tmp_path / "VERSION"
    version_file.write_text("1.0.0\n", encoding="utf-8")
    monkeypatch.delenv("BOT_VERSION", raising=False)
    monkeypatch.setenv("BOT_COMMIT_SHA", "deadbeef")
    monkeypatch.setenv("BOT_BUILD_TIME", "2026-12-13T09:00:00Z")

    expected_ts = int(datetime(2026, 12, 13, 9, 0, 0, tzinfo=timezone.utc).timestamp())
    info = version.get_build_info(version_file=version_file, repo_root=tmp_path)

    assert info.version == "1.0.0"
    assert info.commit_sha == "deadbee"
    assert info.build_time == "2026-12-13T09:00:00Z"
    assert info.build_timestamp == expected_ts
    assert version.format_build_time_discord(info) == f"<t:{expected_ts}:R>"


def test_format_build_time_discord_handles_unknown_and_invalid(monkeypatch, tmp_path):
    version_file = tmp_path / "VERSION"
    version_file.write_text("1.0.0\n", encoding="utf-8")
    monkeypatch.setenv("BOT_COMMIT_SHA", "1122334")

    monkeypatch.setenv("BOT_BUILD_TIME", "unknown")
    unknown_info = version.get_build_info(version_file=version_file, repo_root=tmp_path)
    assert unknown_info.build_timestamp is None
    assert version.format_build_time_discord(unknown_info) == "unknown"

    monkeypatch.setenv("BOT_BUILD_TIME", "not-an-iso-timestamp")
    invalid_info = version.get_build_info(version_file=version_file, repo_root=tmp_path)
    assert invalid_info.build_timestamp is None
    assert version.format_build_time_discord(invalid_info) == "not-an-iso-timestamp"
