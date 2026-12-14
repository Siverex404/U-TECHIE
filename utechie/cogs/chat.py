import asyncio
import logging
import random
import time
from typing import TYPE_CHECKING

import discord
from discord.ext import commands

from .. import config
from ..ai import PING, RANDOM, REPLY, Reply

if TYPE_CHECKING:
    from ..bot import UTechie

log = logging.getLogger(__name__)

FALLBACK_REPLY = Reply("worried", "Uy, se me cruzaron los cables un momento. Intenta de nuevo en un ratito.")


def roll(odds: int, rng: random.Random | None = None) -> bool:
    """True con probabilidad 1/odds."""
    return (rng or random).randrange(odds) == 0


class Chat(commands.Cog):
    def __init__(self, bot: "UTechie", rng: random.Random | None = None):
        self.bot = bot
        self.rng = rng
        self._sem = asyncio.Semaphore(config.MAX_CONCURRENT_AI)
        self._last_random: dict[int, float] = {}

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message) -> None:
        # Nunca reaccionar a bots ni webhooks (incluye los propios): evita bucles
        if message.author.bot or message.webhook_id is not None or message.guild is None:
            return

        kind = None
        if await self._is_reply_to_us(message):
            kind = REPLY
        elif self.bot.user in message.mentions:
            kind = PING
        elif roll(config.REPLY_ODDS, self.rng):
            # La tirada va primero para consultar la base de datos solo cuando hace falta
            if not (await self.bot.storage.get_prefs(message.author.id)).no_reply:
                kind = RANDOM

        if roll(config.REACT_ODDS, self.rng):
            await self._react(message)
        if kind:
            await self._respond(message, kind)

    async def _is_reply_to_us(self, message: discord.Message) -> bool:
        ref = message.reference
        if ref is None or ref.message_id is None:
            return False
        target = ref.resolved
        if not isinstance(target, discord.Message):
            try:
                target = await message.channel.fetch_message(ref.message_id)
            except discord.HTTPException:
                return False
        if target.author.id == self.bot.user.id:  # mensajes enviados sin webhook (fallback)
            return True
        return await self.bot.webhooks.owns(target)

    async def _react(self, message: discord.Message) -> None:
        try:
            await message.add_reaction((self.rng or random).choice(config.REACTION_EMOJIS))
        except discord.HTTPException:
            pass

    def _clean(self, message: discord.Message) -> str:
        text = message.clean_content.replace(f"@{message.guild.me.display_name}", "")
        return " ".join(text.split())

    async def _history(self, message: discord.Message) -> list[dict]:
        previous = [m async for m in message.channel.history(limit=config.CONTEXT_MESSAGES, before=message)]
        turns = []
        for m in reversed(previous):
            text = " ".join(m.clean_content.split())
            if not text:
                continue
            if m.author.id == self.bot.user.id or await self.bot.webhooks.owns(m):
                turns.append({"role": "assistant", "content": text})
            else:
                turns.append({"role": "user", "content": f"{m.author.display_name}: {text}"})
        turns.append({"role": "user", "content": f"{message.author.display_name}: {self._clean(message) or 'hola'}"})
        return turns

    async def _respond(self, message: discord.Message, kind: str) -> None:
        channel = message.channel
        if kind == RANDOM:
            now = time.monotonic()
            if now - self._last_random.get(channel.id, 0.0) < config.RANDOM_REPLY_COOLDOWN:
                return
            self._last_random[channel.id] = now

        prefs = await self.bot.storage.get_prefs(message.author.id)
        reply = None
        try:
            history = await self._history(message)
            async with self._sem, channel.typing():
                reply = await self.bot.ai.generate(
                    kind, history, bot_name=self.bot.user.name, size_pref=prefs.message_size
                )
        except Exception:
            log.exception("Fallo al generar la respuesta de IA")

        if reply is None:
            if kind == RANDOM:  # BotReplyM nadie la pidio: mejor callar
                return
            reply = FALLBACK_REPLY

        await self.bot.webhooks.send(
            channel, reply.text, reply.emotion, reply_to=None if kind == PING else message
        )


async def setup(bot: "UTechie") -> None:
    await bot.add_cog(Chat(bot))
