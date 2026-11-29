import discord
from discord.ext import commands
from discord import app_commands
from utils.embeds import BotEmbeds
from modals.embed_builder_modal_ import EmbedBuilderModal
import utils.shared_vars as SharedVars

class Utils(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    embed_cmd_grp = app_commands.Group(name="embed", description="Commands for making and edit pretty embeds")

    @embed_cmd_grp.command(name="builder", description="Create an embed from scratch")
    @SharedVars.Config.is_mod_or_admin()
    async def builder(self, interaction: discord.Interaction):
        await interaction.response.send_modal(EmbedBuilderModal())

    @app_commands.command(name='ping', description='A ping command to test if the bot is online')
    async def ping(self, interaction: discord.Interaction):
        latency = round(self.bot.latency * 1000)
        embed = BotEmbeds.ping_embed(latency)
        await  interaction.response.send_message(embed=embed)

    @app_commands.command(name="help", description="Shows a list of commands that PocketBot comes with")
    async def help(self, interaction: discord.Interaction):
        embed = BotEmbeds.help_embed()

        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="adminhelp", description="Shows a list of admin commands that PocketBot comes with")
    async def admin_help(self, interaction: discord.Interaction):
        embed = BotEmbeds.admin_help_embed()

        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="credits", description="Show the people behind PocketBot")
    async def credits(self, interaction: discord.Interaction):
        embed = discord.Embed(title="PocketBot credits", color=SharedVars.primary_colour)
        embed.add_field(name="Contributors", value=(
            "[@ro_mihaiu](https://discord.ro-mihaiu.xyz)\n"
            "[@mr.absolution](https://discord.com/users/1336019718644957195)"
        ))
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name='about', description='Information about the bot')
    async def about(self, interaction: discord.Interaction):
        embed, bot_icon, dev_icon = BotEmbeds.about_embed(ver="v0.1.0")
        await interaction.response.send_message(embed=embed, files=[bot_icon, dev_icon])

async def setup(bot: commands.Bot):
    await bot.add_cog(Utils(bot=bot))