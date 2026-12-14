from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

if TYPE_CHECKING:
    from ..bot import UTechie


def _usage(command: app_commands.Command) -> str:
    params = " ".join(f"<{p.display_name}>" if p.required else f"[{p.display_name}]" for p in command.parameters)
    return f"/{command.qualified_name} {params}".strip()


class Help(commands.Cog):
    def __init__(self, bot: "UTechie"):
        self.bot = bot

    @app_commands.command(name="help", description="Muestra la lista de comandos del bot")
    async def help(self, interaction: discord.Interaction) -> None:
        # Se arma desde el arbol de comandos: cualquier comando nuevo aparece aqui sin tocar este archivo
        commands_ = sorted(self.bot.tree.walk_commands(), key=lambda c: c.qualified_name)
        lines = [f"**{_usage(c)}**\n{c.description}" for c in commands_ if isinstance(c, app_commands.Command)]
        embed = discord.Embed(title="Comandos de U-TECHIE", description="\n\n".join(lines), color=0x3FCEFF)
        embed.set_footer(text="También puedes mencionarme (@U-TECHIE) o responderme para hablar conmigo.")
        await interaction.response.send_message(embed=embed, ephemeral=True)


async def setup(bot: "UTechie") -> None:
    await bot.add_cog(Help(bot))
