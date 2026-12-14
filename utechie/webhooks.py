import logging

import discord
from discord.utils import MISSING

from .faces import face_url

log = logging.getLogger(__name__)

QUOTE_LEN = 80


class WebhookSender:
    """Envia los mensajes del bot por webhook para poder cambiar la cara (avatar) en cada mensaje.

    Se reutiliza un webhook por canal (Discord limita a 15 por canal). Los webhooks no pueden hacer reply
    nativo, asi que `reply_to` se emula con una cita + mencion.
    """

    def __init__(self, bot: discord.Client):
        self.bot = bot
        self._by_channel: dict[int, discord.Webhook] = {}
        self._ids: set[int] = set()  # ids de todos los webhooks creados por el bot que hemos visto
        self._loaded: set[int] = set()  # canales cuyos webhooks ya se listaron

    @staticmethod
    def _split(channel) -> tuple[discord.abc.GuildChannel | None, discord.Thread | None]:
        """Devuelve (canal que posee el webhook, hilo si aplica)."""
        if isinstance(channel, discord.Thread):
            return channel.parent, channel
        return channel, None

    async def _load(self, root: discord.TextChannel) -> None:
        if root.id in self._loaded:
            return
        for hook in await root.webhooks():
            # `token` solo viene en los webhooks que creo este bot (los unicos con los que se puede enviar)
            if hook.user and hook.user.id == self.bot.user.id and hook.token:
                self._ids.add(hook.id)
                self._by_channel.setdefault(root.id, hook)
        self._loaded.add(root.id)

    async def _webhook_for(self, root: discord.TextChannel) -> discord.Webhook:
        await self._load(root)
        hook = self._by_channel.get(root.id)
        if hook is None:
            hook = await root.create_webhook(name=self.bot.user.name, reason="Mensajes de U-TECHIE con cara")
            self._ids.add(hook.id)
            self._by_channel[root.id] = hook
        return hook

    async def owns(self, message: discord.Message) -> bool:
        """True si el mensaje lo envio este bot a traves de uno de sus webhooks."""
        if message.webhook_id is None:
            return False
        if message.webhook_id not in self._ids:
            root, _ = self._split(message.channel)
            if not isinstance(root, discord.TextChannel):
                return False
            try:
                await self._load(root)
            except discord.HTTPException:
                return False
        return message.webhook_id in self._ids

    @staticmethod
    def _compose(text: str, reply_to: discord.Message | None) -> tuple[str, discord.AllowedMentions]:
        if reply_to is None:
            return text[:2000], discord.AllowedMentions.none()
        snippet = " ".join(reply_to.clean_content.split())
        if len(snippet) > QUOTE_LEN:
            snippet = snippet[: QUOTE_LEN - 1] + "…"
        header = f"> **{reply_to.author.display_name}:** {snippet}\n" if snippet else ""
        content = f"{header}{reply_to.author.mention} {text}"
        return content[:2000], discord.AllowedMentions(everyone=False, roles=False, users=[reply_to.author])

    async def send(
        self,
        channel: discord.abc.Messageable,
        text: str,
        emotion: str,
        *,
        reply_to: discord.Message | None = None,
    ) -> None:
        content, mentions = self._compose(text, reply_to)
        root, thread = self._split(channel)
        if isinstance(root, discord.TextChannel):
            for _ in range(2):  # el segundo intento es por si borraron el webhook
                try:
                    hook = await self._webhook_for(root)
                    await hook.send(
                        content,
                        username=self.bot.user.name,
                        avatar_url=face_url(emotion),
                        thread=thread or MISSING,
                        allowed_mentions=mentions,
                    )
                    return
                except discord.NotFound:
                    self._by_channel.pop(root.id, None)
                    self._loaded.discard(root.id)
                except discord.Forbidden:
                    log.warning("Sin permiso de Manage Webhooks en #%s; envio sin cara", root.name)
                    break
        await channel.send(content, allowed_mentions=mentions)
