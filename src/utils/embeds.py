import discord
from discord import Embed
from pathlib import Path
import utils.shared_vars as shared_vars
from mcstatus import JavaServer

BASE_DIR = Path(__file__).resolve().parent.parent.parent
ICON_PATH = BASE_DIR / "assets" / "images" / "PH_icon.png"
DEV_ICON_PATH = BASE_DIR / "assets" / "images" / "absyllute.jpg"


class BotEmbeds:

    @staticmethod
    def logs_embed(title: str | None, desc: str):
        eb = Embed(
            color=shared_vars.info_colour,
            title=title,
            description=desc 
        )

        return eb

    @staticmethod
    def info_embed(title: str, desc: str):
        eb = Embed(
            color=shared_vars.info_colour,
            description=desc,
            title=title
        )

        return eb

    ## -- ## -- ## -- ## SMP Related ## -- ## -- ##
    @staticmethod
    def smp_error_embed(error: str) -> Embed: # Error not being of type Exception is fully intentional as it allows for easier str() comparisons... ~Absyllute
        eb = Embed(
            title="Error",
            description=f"An error occoured: \"{error}\""
        )

        return eb

    @staticmethod
    def smp_embed(latency: float, online_players: int) -> Embed:
        eb = Embed(
            title="SMP Status",
            color=shared_vars.primary_colour
        )

        eb.add_field(
            name="Online Players:",
            value=f"**{online_players}**",
            inline=False
        )

        eb.add_field(
            name="Reponse Latency:",
            value=f"`{latency}ms` (Actual ping is lower in-game)",
            inline=False
        )

        eb.add_field(
            name="🟢️ Server Online!",
            value=""
        )

        return eb

    @staticmethod
    def ip_embed(
        embed_title: str | None = None,
        java_link: str | None = None,
        bedrock_link: str | None = None,
        bedrock_port: int | None = None,
        embed_desc: str | None = None
        ) -> Embed:
        eb = Embed(
            title=f"{embed_title}",
            description=f"{embed_desc}",
            color=shared_vars.primary_colour
        )

        if java_link:
            eb.add_field(
                name="Java Edition:",
                value=f"`{java_link}`",
                inline=True
            )

        if bedrock_link and bedrock_port:
            eb.add_field(
                name="Bedrock Edition:",
                value=f"`{bedrock_link}` \n Port: `{bedrock_port}`",
                inline=True
            )

        return eb

    ## -- ## -- ## -- ## Util Commands ## -- ## -- ##

    @staticmethod
    def succsess_embed(success_message: str) -> Embed:
        eb = discord.Embed(
            title="Success!",
            description=f"{success_message}",
            color=shared_vars.primary_colour
        )

        return eb

    @staticmethod
    def error_embed(error_message: str) -> Embed:
        eb = discord.Embed(
            title="Error...",
            description=f"{error_message}",
            color=shared_vars.error_colour
        )

        return eb


    @staticmethod
    def ping_embed(latency: int) -> Embed:
        embed = discord.Embed(
            title='**Pong! PocketBot is online!!**',
            description=f'**Round Latency:** `{latency}ms`',
            color=shared_vars.primary_colour
        )

        embed.set_footer(text="Bot by @Absyllute")

        return embed
    @staticmethod
    def about_embed(ver: str) -> tuple[Embed, discord.File, discord.File]:
        bot_icon = discord.File(ICON_PATH, filename="ico.png")
        dev_icon = discord.File(DEV_ICON_PATH, filename="absyllute.png")
        eb = discord.Embed(
            title="PocketBot",
            description="The official bot for the PocketHost Discord server",
            color=shared_vars.primary_colour
        )

        eb.add_field(name="Version", value=f"{ver} | Updated: 29 August 2026")
        eb.add_field(name="Framework", value="discord.py", inline=False)

        eb.set_footer(text="Bot developed by @absyllute", icon_url="attachment://absyllute.png")
        eb.set_thumbnail(url="attachment://ico.png")

        return eb, bot_icon, dev_icon

    @staticmethod
    def admin_help_embed() -> Embed:
        eb = discord.Embed(
            title="Admin Commands",
            colour=shared_vars.primary_colour
        )

        eb.add_field(
            name="`/adminhelp`",
            value="Shows this *helpful* menu"
        )

        eb.add_field(
            name="`/modrole`",
            value="Manage roles in the modrole group"
        )

        eb.add_field(
            name="`/joinlink`",
            value="Manage the server's join link"
        )

        eb.add_field(
            name="`/embed builder`",
            value="Send custom embeds"
        )

        eb.add_field(
            name="`/gw`",
            value="Run and manage giveaways"
        )

        return eb
    @staticmethod
    def help_embed() -> Embed:
        eb = discord.Embed(
            title="Help!",
            description="Here's a list of comands :)",
            color=shared_vars.primary_colour
        )

        eb.add_field(
            name="`/help`",
            value="Shows a list of *useful* commands"
        )

        eb.add_field(
            name="`/about`",
            value="Shows information about the bot"
        )


        eb.add_field(
            name="`/ping`",
            value="Tests if the bot is online"
        )

        eb.add_field(
            name="`/ip`",
            value="Shows the join link for the SMP"
        )

        eb.add_field(
            name="`/modmail`",
            value="Send modmail"
        )

        eb.add_field(
            name="`/logs`",
            value="Send and manage server logs"
        )

        eb.add_field(
            name="`/credits`",
            value="See who contributed to the developemnt of PocketBot"
        )

        

        return eb