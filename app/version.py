from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_VERSION_FILE = REPO_ROOT / "VERSION"
UNKNOWN_VALUE = "unknown"


@dataclass(frozen=True)
class BuildInfo:
    version: str
    commit_sha: str
    build_time: str | None
    build_timestamp: int | None


def _is_known(value: str | None) -> bool:
    if value is None:
        return False
    stripped = value.strip()
    return bool(stripped) and stripped.casefold() != UNKNOWN_VALUE


def read_version(version_file: Path = DEFAULT_VERSION_FILE) -> str:
    env_version = os.environ.get("BOT_VERSION", "").strip()
    if _is_known(env_version):
        return env_version

    try:
        file_version = version_file.read_text(encoding="utf-8").strip()
    except OSError:
        return UNKNOWN_VALUE
    return file_version or UNKNOWN_VALUE


def _read_git_short_sha(repo_root: Path = REPO_ROOT) -> str | None:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short=7", "HEAD"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=True,
            timeout=2,
        )
    except (OSError, subprocess.SubprocessError):
        return None

    sha = result.stdout.strip()
    if not sha:
        return None
    return sha[:7]


def read_commit_sha(repo_root: Path = REPO_ROOT) -> str:
    env_sha = os.environ.get("BOT_COMMIT_SHA", "").strip()
    if _is_known(env_sha):
        return env_sha[:7]

    git_sha = _read_git_short_sha(repo_root)
    if git_sha:
        return git_sha
    return UNKNOWN_VALUE


def parse_build_timestamp(build_time: str | None) -> int | None:
    if not _is_known(build_time):
        return None

    assert build_time is not None
    normalized = build_time.strip()
    if normalized.endswith(("Z", "z")):
        normalized = f"{normalized[:-1]}+00:00"

    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return None

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return int(parsed.timestamp())


def read_build_time() -> str | None:
    raw = os.environ.get("BOT_BUILD_TIME", "").strip()
    if not _is_known(raw):
        return None
    return raw


def get_build_info(
    *,
    version_file: Path = DEFAULT_VERSION_FILE,
    repo_root: Path = REPO_ROOT,
) -> BuildInfo:
    build_time = read_build_time()
    return BuildInfo(
        version=read_version(version_file),
        commit_sha=read_commit_sha(repo_root),
        build_time=build_time,
        build_timestamp=parse_build_timestamp(build_time),
    )


def format_build_time_discord(build_info: BuildInfo) -> str:
    if build_info.build_timestamp is not None:
        return f"<t:{build_info.build_timestamp}:R>"
    if build_info.build_time:
        return build_info.build_time
    return UNKNOWN_VALUE
