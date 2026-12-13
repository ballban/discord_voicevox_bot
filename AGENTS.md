# Repository Guidelines for Agents

## Version Management (`VERSION`)

- Whenever you modify code, configuration, or deployment files for a new update/commit, **bump the `VERSION` file** at the repository root following Semantic Versioning (`MAJOR.MINOR.PATCH`):
  - `PATCH` (`1.0.0` -> `1.0.1`): bug fixes, refactors, CI/Docker/config tweaks, documentation updates.
  - `MINOR` (`1.0.x` -> `1.1.0`): new user-facing features or slash commands.
  - `MAJOR` (`1.x.y` -> `2.0.0`): breaking changes to config, persistence schema, or deployment requirements.
- `app/version.py` reads `VERSION` (unless overridden by `BOT_VERSION`), so updating `VERSION` ensures startup logs and `/bot_status` clearly reflect each deployed release alongside `BOT_COMMIT_SHA` and `BOT_BUILD_TIME`.

## Project & Deployment Conventions

- Application code lives under `app/` with `main.py` as the entry point; keep module imports free of side effects (do not connect to Discord or VOICEVOX on import).
- Required token environment variable is uppercase `DISCORD_TOKEN` (do not reintroduce lowercase `discord_token`).
- `docker-compose.yml` targets QNAP Container Station (`ghcr.io/ballban/discord_voicevox_bot:latest`, Watchtower label enabled, and `env_file: /share/Container/discord_voicevox_bot/.env`).
- Never commit `.env`, `.vscode/`, `data/user_data.json`, or generated `audio/` `.wav` files.

## Verification

Before committing or finishing changes, run:

```powershell
python -m pytest -v
python -m flake8 . --exclude=.venv --count --select=E9,F63,F7,F82 --show-source --statistics
python -m flake8 . --exclude=.venv --count --max-complexity=10 --max-line-length=127 --statistics
```
