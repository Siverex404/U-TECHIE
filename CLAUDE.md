# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

U-TECHIE is a Discord bot (the mascot of UTEC) written in Python with discord.py. It answers with Groq-generated text, sending each message through a webhook so the avatar changes to a "face" matching the message's emotion. User-facing text and AI prompts are in Spanish.

## Commands

```bash
python -m venv .venv && .venv/Scripts/pip install -r requirements-dev.txt   # Windows venv; requirements.txt = runtime only
cp .env.example .env        # then fill DISCORD_TOKEN and GROQ_API_KEY
python main.py              # run the bot (run.bat restarts it automatically if it exits)
pytest                      # all tests (pytest.ini sets pythonpath=. and testpaths=tests)
pytest tests/test_logic.py::test_storage_prefs_are_per_user   # single test
```

There is no linter configured. Slash commands are always synced globally on startup, so command changes can take a little while to show up in Discord. `DEV_GUILD_ID` (optional) only clears leftover guild-scoped copies of the commands in that server to avoid duplicates. The Dockerfile is the deployment path (Railway/VPS); mount `/app/data` as a volume to keep the SQLite file.

## Architecture

`main.py` → `utechie/bot.py` (`UTechie`, a `commands.Bot`) which owns three shared services as attributes that the cogs use: `bot.storage` (`storage.py`), `bot.ai` (`ai.py`), `bot.webhooks` (`webhooks.py`). `setup_hook` loads the cogs in `utechie/cogs/` and syncs the slash-command tree. Tunables (odds, context size, cooldown, reaction emojis) live in `utechie/config.py`.

**Message flow (`cogs/chat.py`, `on_message`)** — the core of the bot. Messages from bots/webhooks (including our own) are ignored. Then, in precedence order, a message is classified as:
- `REPLY` (MfromReply): it replies to one of the bot's messages → short answer;
- `PING` (MfromPing): the bot is @mentioned → normal-length answer;
- `RANDOM` (BotReplyM): 1/8 roll (`REPLY_ODDS`), skipped for users who ran `/dont-reply-me` → short answer, per-channel cooldown, silent if Groq fails.
A separate, independent 1/12 roll (`REACT_ODDS`) adds a reaction; it is unaffected by `/dont-reply-me`. The kind chooses the length rule in the system prompt (`ai.LENGTH_RULES`), and the author's `/message-size` text is appended to it.

**AI output contract** — `ai.py` asks Groq (JSON mode) for `{"emotion", "text"}`. `emotion` must be a key of `faces.FACES`; anything else falls back to `neutral`. The prompt's emotion list is generated from `FACES`, so adding a face = adding one entry there (plus the PNG in `Faces/`).

**Faces/webhooks** — `webhooks.WebhookSender` reuses one bot-owned webhook per channel (Discord caps webhooks per channel), sends with the bot's name and `avatar_url=faces.face_url(emotion)`. Threads send through the parent channel's webhook. If the bot lacks Manage Webhooks it falls back to a plain `channel.send` (no face). Detecting "a reply to the bot" depends on `WebhookSender.owns()` (webhook creator == bot), since webhook messages aren't authored by the bot user.

**Slash commands** — `cogs/settings.py` (`/dont-reply-me` is a toggle, `/message-size`, `/message-size-reset`; per-user prefs persisted in SQLite, `storage.py`) and `cogs/help.py`. `/help` walks `bot.tree` at call time, so any new `app_commands` command appears in it automatically; just give new commands a `description`.

## Non-obvious constraints

- Webhooks cannot send native Discord replies. `reply_to` in `WebhookSender.send` is emulated with a `> quote` line plus a mention of the author; mentions are limited via `AllowedMentions` so the AI can never ping `@everyone`.
- Avatars are fetched by Discord from `FACES_BASE_URL` (default: raw.githubusercontent.com for this repo's `Faces/` folder), so the GitHub repo must be public and `Faces/` pushed. File names are kept as-is (`^^.png`, `@m@.png`, `Exited.png` [sic]) and URL-encoded in `faces.face_url`.
- `message_content` is a privileged intent: it must be enabled in the Discord Developer Portal or the bot receives empty messages. The bot needs these permissions in channels: View Channels, Send Messages (and in Threads), Read Message History, Add Reactions, Manage Webhooks.
- `UTechie.on_message` is intentionally a no-op (there are no prefix commands); cog listeners still fire.
- `Storage` uses one shared `sqlite3` connection guarded by a lock and called through `asyncio.to_thread`; `":memory:"` works for tests.
