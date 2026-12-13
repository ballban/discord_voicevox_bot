import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace

from app.commands import register_commands


class _CommandTree:
    def __init__(self):
        self.commands = {}

    def command(self, **kwargs):
        def decorate(callback):
            self.commands[kwargs["name"]] = callback
            return callback

        return decorate


class _Response:
    def __init__(self):
        self.messages = []

    async def send_message(self, content, **kwargs):
        self.messages.append((content, kwargs))


class _UserData:
    def get_user(self, _user_id):
        raise AssertionError("invalid command input must not access user data")

    def save_user(self, _user):
        raise AssertionError("invalid command input must not save user data")


class _VoiceVox:
    speaker_dict = {"ずんだもん": {"ノーマル": 3}}


class _Bot:
    def __init__(self):
        self.tree = _CommandTree()
        self.voicevox = _VoiceVox()
        self.user_data = _UserData()
        self.voice_clients = []


def _commands():
    bot = _Bot()
    register_commands(bot)
    return bot.tree.commands


def test_set_voice_rejects_unknown_speaker_and_style():
    async def scenario():
        command = _commands()["set_voice"]
        interaction = SimpleNamespace(
            response=_Response(),
            user=SimpleNamespace(id=1),
        )

        await command(interaction, "存在しない話者")
        assert interaction.response.messages == [
            ("指定した音声またはスタイルが見つからないのだ。", {})
        ]

        interaction.response.messages.clear()
        await command(interaction, "ずんだもん", 999)
        assert interaction.response.messages == [
            ("指定した音声またはスタイルが見つからないのだ。", {})
        ]

    asyncio.run(scenario())


def test_style_autocomplete_matches_style_name():
    async def scenario():
        bot = _Bot()
        bot.voicevox.speaker_dict = {
            "ずんだもん": {"ノーマル": 3, "あまあま": 4},
        }
        register_commands(bot)
        callback = bot.tree.commands[
            "set_voice"
        ].__discord_app_commands_param_autocomplete__["style_id"]
        interaction = SimpleNamespace(
            namespace=SimpleNamespace(speaker_name="ずんだもん")
        )

        results = await callback(interaction, "あまあ")

        assert [(choice.name, choice.value) for choice in results] == [
            ("あまあま", 4),
        ]

    asyncio.run(scenario())


def test_join_rejects_nonexistent_text_channel_values():
    async def scenario():
        interaction = SimpleNamespace(
            guild=SimpleNamespace(
                text_channels=[SimpleNamespace(id=10)],
                voice_client=None,
            ),
            user=SimpleNamespace(
                voice=SimpleNamespace(channel=SimpleNamespace(id=20)),
            ),
            channel=SimpleNamespace(id=10),
            response=_Response(),
        )
        bot = _Bot()
        register_commands(bot)
        command = bot.tree.commands["join"]

        for value in ("not-a-channel-id", "999"):
            interaction.response.messages.clear()
            await command(interaction, value)
            assert interaction.response.messages == [
                ("指定した文字チャンネルが見つからないのだ。", {})
            ]

    asyncio.run(scenario())


def test_bot_status_reports_version_commit_build_time_and_voicevox(monkeypatch):
    monkeypatch.setenv("BOT_VERSION", "1.2.3")
    monkeypatch.setenv("BOT_COMMIT_SHA", "deadbeef999")
    monkeypatch.setenv("BOT_BUILD_TIME", "2026-12-13T09:00:00Z")
    expected_ts = int(datetime(2026, 12, 13, 9, 0, 0, tzinfo=timezone.utc).timestamp())

    async def scenario():
        bot = _Bot()
        bot.voicevox.url = "http://voicevox:50021/"
        bot.voicevox.speaker_dict = {"ずんだもん": {"ノーマル": 3, "あまあま": 4}}
        register_commands(bot)
        command = bot.tree.commands["bot_status"]
        interaction = SimpleNamespace(response=_Response())

        await command(interaction)

        assert len(interaction.response.messages) == 1
        content, kwargs = interaction.response.messages[0]
        assert kwargs == {"ephemeral": True}
        assert "1.2.3" in content
        assert "deadbee" in content
        assert f"<t:{expected_ts}:R>" in content
        assert "2" in content
        assert "http://voicevox:50021/" in content

    asyncio.run(scenario())
