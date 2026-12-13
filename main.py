import logging

from app.bot import create_bot
from app.config import Settings
from app.version import get_build_info


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    build_info = get_build_info()
    logging.getLogger(__name__).info(
        "Starting discord_voicevox_bot version=%s commit=%s built=%s",
        build_info.version,
        build_info.commit_sha,
        build_info.build_time or "unknown",
    )
    settings = Settings.from_env()
    bot = create_bot(settings)
    bot.run(settings.discord_token)


if __name__ == "__main__":
    main()
