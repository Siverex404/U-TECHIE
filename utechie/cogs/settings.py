from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

if TYPE_CHECKING:
    from ..bot import UTechie


class Settings(commands.Cog):
    def __init__(self, bot: "UTechie"):
        self.bot = bot

    @app_commands.command(
        name="dont-reply-me",
        description="Activa o desactiva que el bot te responda sin que se lo pidas (solo para ti)",
    )
    async def dont_reply_me(self, interaction: discord.Interaction) -> None:
        disabled = await self.bot.storage.toggle_no_reply(interaction.user.id)
        if disabled:
            msg = "Listo, ya no te responderé mensajes por mi cuenta. Usa /dont-reply-me otra vez para reactivarlo."
        else:
            msg = "Listo, volveré a responderte de vez en cuando. Usa /dont-reply-me otra vez para desactivarlo."
        await interaction.response.send_message(msg, ephemeral=True)

    @app_commands.command(
        name="message-size",
        description="Cambia el tamaño de los mensajes que el bot te escribe (ej: una sola oración)",
    )
    @app_commands.describe(instruccion="Cómo quieres que sea el tamaño, ej: quiero que me hables en una sola oración")
    async def message_size(self, interaction: discord.Interaction, instruccion: app_commands.Range[str, 1, 200]) -> None:
        await self.bot.storage.set_message_size(interaction.user.id, instruccion)
        await interaction.response.send_message(
            f"Anotado: «{instruccion}». Usa /message-size-reset para volver al tamaño normal.", ephemeral=True
        )

    @app_commands.command(
        name="message-size-reset",
        description="Vuelve al tamaño normal de los mensajes del bot",
    )
    async def message_size_reset(self, interaction: discord.Interaction) -> None:
        await self.bot.storage.set_message_size(interaction.user.id, None)
        await interaction.response.send_message("Listo, vuelvo a escribirte con mi tamaño normal.", ephemeral=True)


async def setup(bot: "UTechie") -> None:
    await bot.add_cog(Settings(bot))
