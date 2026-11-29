import asyncio
import logging
import sqlite3
from os import environ

import aiohttp
import discord
from discord import app_commands
from discord.ext import commands, tasks

import bot_backend
from utils.support_guides import ArticleIndex, SITE, TOPICS, guide_for


class Modmail(commands.Cog):
    mail = app_commands.Group(name="modmail", description="Contact the PocketHost support team")

    def __init__(self, bot):
        self.bot = bot
        self.guild_id = int(environ["DEV_GUILD_ID"])
        self.lock = asyncio.Lock()
        self.urls = []
        self.db = sqlite3.connect("prod.db")
        self.db.execute("CREATE TABLE IF NOT EXISTS modmail (guild INTEGER, user INTEGER, "
                        "channel INTEGER UNIQUE, PRIMARY KEY (guild, user))")

    async def cog_load(self):
        self.refresh_guides.start()

    async def cog_unload(self):
        self.refresh_guides.cancel()
        self.db.close()

    @tasks.loop(hours=6)
    async def refresh_guides(self):
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as session:
                async with session.get(SITE + "/blog") as response:
                    response.raise_for_status()
                    index = ArticleIndex()
                    index.feed(await response.text())
                    if index.urls:
                        self.urls = index.urls
        except (aiohttp.ClientError, asyncio.TimeoutError, UnicodeError):
            logging.getLogger(__name__).warning("Could not refresh PocketHost guides", exc_info=True)

    def ticket(self, user_id):
        row = self.db.execute("SELECT channel FROM modmail WHERE guild=? AND user=?",
                              (self.guild_id, user_id)).fetchone()
        return row[0] if row else None

    @commands.Cog.listener()
    async def on_guild_channel_delete(self, channel):
        with self.db:
            self.db.execute("DELETE FROM modmail WHERE channel=?", (channel.id,))

    @mail.command(name="open", description="Open a private ticket and continue by DM")
    @app_commands.choices(topic=[app_commands.Choice(name=t, value=t) for t in TOPICS])
    async def open_ticket(self, interaction: discord.Interaction, topic: str,
                          details: app_commands.Range[str, 1, 1500]):
        await interaction.response.defer(ephemeral=True)
        guild = interaction.guild
        if not guild or guild.id != self.guild_id:
            return await interaction.followup.send("Open your ticket in the PocketHost Discord.")
        user = interaction.user
        async with self.lock:
            if self.ticket(user.id):
                return await interaction.followup.send("Your ticket is open. DM me to add details.")
            staff = bot_backend.check_modroles(guild.id)
            overwrites = {guild.default_role: discord.PermissionOverwrite(view_channel=False),
                          guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True)}
            for role_id in staff:
                role = guild.get_role(role_id)
                if role and role != guild.default_role:
                    overwrites[role] = discord.PermissionOverwrite(view_channel=True, send_messages=True)
            try:
                channel = await guild.create_text_channel(f"ticket-{user.id}", overwrites=overwrites,
                                                          topic=f"modmail:{user.id}")
            except discord.HTTPException:
                return await interaction.followup.send("Could not create your ticket. Ask a moderator to check my channel permissions.")
            try:
                await channel.send(f"**{topic}** from <@{user.id}>\n{details}",
                                   allowed_mentions=discord.AllowedMentions.none())
            except discord.HTTPException:
                await channel.delete()
                return await interaction.followup.send("Your message could not be filed. Please try again.")
            with self.db:
                self.db.execute("INSERT INTO modmail VALUES (?, ?, ?)", (guild.id, user.id, channel.id))
        guide = guide_for(topic, self.urls)
        message = "Your ticket is open. DM me here to send more details to the support team."
        if guide:
            message += f"\nPocketHost guide: {guide}"
        try:
            await user.send(message)
        except discord.HTTPException:
            message += "\nI couldn’t DM you. Enable DMs from this server to receive replies."
        await interaction.followup.send(message)

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot or not isinstance(message.channel, discord.DMChannel):
            return
        channel_id = self.ticket(message.author.id)
        channel = self.bot.get_channel(channel_id) if channel_id else None
        if not channel:
            return await message.channel.send("Use /modmail open in the PocketHost Discord first.")
        try:
            if message.content:
                await channel.send(message.content, allowed_mentions=discord.AllowedMentions.none())
            for attachment in message.attachments:
                await channel.send(attachment.url, allowed_mentions=discord.AllowedMentions.none())
            if not message.content and not message.attachments:
                await message.channel.send("Please send text or an attachment.")
        except discord.HTTPException:
            await message.channel.send("Delivery was interrupted. Please check with staff before resending.")

    def requester_id(self, interaction):
        channel = interaction.channel
        member = interaction.user
        if (interaction.guild_id == self.guild_id and isinstance(channel, discord.TextChannel)
                and isinstance(member, discord.Member)):
            staff = bot_backend.check_modroles(self.guild_id)
            if member.guild_permissions.administrator or any(
                    role.id in staff for role in member.roles if role != interaction.guild.default_role):
                row = self.db.execute("SELECT user FROM modmail WHERE guild=? AND channel=?",
                                      (self.guild_id, channel.id)).fetchone()
                return row[0] if row else None

    @mail.command(name="reply", description="Send a staff reply to the ticket owner's DMs")
    async def reply(self, interaction: discord.Interaction, message: app_commands.Range[str, 1, 1900]):
        uid = self.requester_id(interaction)
        if not uid:
            return await interaction.response.send_message("Use this as staff inside a ticket.", ephemeral=True)
        await interaction.response.defer(ephemeral=True)
        try:
            user = await self.bot.fetch_user(uid)
            await user.send(f"PocketHost support: {message}", allowed_mentions=discord.AllowedMentions.none())
        except discord.HTTPException:
            return await interaction.followup.send("Reply could not be delivered. The ticket is still open.")
        await interaction.channel.send(f"Reply from {interaction.user.mention}: {message}",
                                       allowed_mentions=discord.AllowedMentions.none())
        await interaction.followup.send("Reply delivered.")

    @mail.command(name="close", description="Close this ticket and keep its staff transcript")
    async def close(self, interaction: discord.Interaction):
        uid = self.requester_id(interaction)
        if not uid:
            return await interaction.response.send_message("Use this as staff inside a ticket.", ephemeral=True)
        await interaction.response.defer(ephemeral=True)
        await interaction.channel.edit(topic=f"closed-modmail:{uid}", name=f"closed-{uid}")
        with self.db:
            self.db.execute("DELETE FROM modmail WHERE channel=?", (interaction.channel.id,))
        try:
            user = await self.bot.fetch_user(uid)
            await user.send("Support closed your ticket. Use /modmail open if you need more help.")
        except discord.HTTPException:
            return await interaction.followup.send("Ticket closed. The DM notification could not be delivered.")
        await interaction.followup.send("Ticket closed and requester notified.")


async def setup(bot):
    await bot.add_cog(Modmail(bot))
