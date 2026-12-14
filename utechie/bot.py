import logging

import discord
from discord.ext import commands

from . import config
from .ai import AI
from .storage import Storage
from .webhooks import WebhookSender

log = logging.getLogger(__name__)

COGS = ("utechie.cogs.chat", "utechie.cogs.settings", "utechie.cogs.help")


class UTechie(commands.Bot):
    def __init__(self) -> None:
        intents = discord.Intents.default()
        intents.message_content = True  # intent privilegiado: activarlo en el Developer Portal
        super().__init__(
            command_prefix=commands.when_mentioned,
            intents=intents,
            allowed_mentions=discord.AllowedMentions.none(),
            status=discord.Status.online,
            activity=discord.Game(name="con UTEC | /help"),
        )
        self.storage = Storage(config.DB_PATH)
        self.ai = AI(config.GROQ_API_KEY, config.GROQ_MODEL)
        self.webhooks = WebhookSender(self)

    async def setup_hook(self) -> None:
        for cog in COGS:
            await self.load_extension(cog)
        # Siempre global: los comandos (incluido /dont-reply-me) deben existir en todos los servidores del bot
        synced = await self.tree.sync()
        log.info("Slash commands sincronizados globalmente: %d", len(synced))
        if config.DEV_GUILD_ID:
            # Borra copias por-servidor de ejecuciones anteriores para no ver cada comando duplicado
            guild = discord.Object(id=config.DEV_GUILD_ID)
            self.tree.clear_commands(guild=guild)
            await self.tree.sync(guild=guild)

    async def on_message(self, message: discord.Message) -> None:
        # No hay comandos con prefijo: omitir process_commands evita errores CommandNotFound en cada @mencion.
        # Los listeners de los cogs (cogs/chat.py) se ejecutan igual.
        pass

    async def on_ready(self) -> None:
        log.info("Conectado como %s en %d servidores", self.user, len(self.guilds))
