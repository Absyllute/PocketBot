import io
import logging
import time as clock

import discord
from discord import app_commands
from discord.ext import commands, tasks

import bot_backend
from utils.giveaways import Giveaways, duration


class EntryButton(discord.ui.View):
    def __init__(self, store):
        super().__init__(timeout=None)
        self.store = store

    @discord.ui.button(label="Enter giveaway", style=discord.ButtonStyle.success, custom_id="pocketbot:giveaway:enter")
    async def enter(self, interaction: discord.Interaction, button: discord.ui.Button):
        result = self.store.enter(interaction.message.id, interaction.guild_id, interaction.user.id, int(clock.time()))
        await interaction.response.send_message(result, ephemeral=True)


class GiveawayCog(commands.Cog):
    gw = app_commands.Group(name="gw", description="Create and enter giveaways", guild_only=True)

    def __init__(self, bot):
        self.bot = bot
        self.store = Giveaways("prod.db")
        self.entries = EntryButton(self.store)

    async def cog_load(self):
        self.bot.add_view(self.entries)
        self.update_posts.start()

    async def cog_unload(self):
        self.update_posts.cancel()
        self.entries.stop()
        self.store.db.close()

    @tasks.loop(seconds=10)
    async def update_posts(self):
        db = self.store.db
        for row in db.execute("SELECT id,guild FROM giveaways WHERE result IS NULL AND ends<=?",
                              (int(clock.time()),)).fetchall():
            self.store.draw(row["id"], row["guild"])
        for row in db.execute("SELECT * FROM giveaways WHERE pending=1").fetchall():
            channel = self.bot.get_partial_messageable(row["channel"])
            try:
                await channel.get_partial_message(row["id"]).edit(
                    content=f"🎉 **{row['prize']}**\nGiveaway ended. Winners: {row['result']}",
                    view=None, allowed_mentions=discord.AllowedMentions.none())
            except discord.NotFound:
                pass  # Deleted post. The participant record remains available.
            except discord.HTTPException:
                logging.getLogger(__name__).warning("Could not update giveaway %s", row["id"])
                continue
            with db:
                db.execute("UPDATE giveaways SET pending=0 WHERE id=? AND result=?", (row["id"], row["result"]))

    @update_posts.before_loop
    async def wait_until_ready(self):
        await self.bot.wait_until_ready()

    async def interaction_check(self, interaction: discord.Interaction):
        member = interaction.user
        if isinstance(member, discord.Member):
            roles = bot_backend.check_modroles(member.guild.id)
            if member.guild_permissions.administrator or any(r.id in roles for r in member.roles if not r.is_default()):
                return True
        await interaction.response.send_message("Only PocketBot staff can manage giveaways.", ephemeral=True)
        return False

    @gw.command(name="create", description="Post a giveaway in this channel")
    @app_commands.describe(time="Duration, for example 30m, 2h or 1d12h (maximum 365 days)")
    async def create(self, interaction: discord.Interaction, winners: app_commands.Range[int, 1, 50],
                     time: str, prize: app_commands.Range[str, 1, 250]):
        seconds = duration(time)
        if not seconds:
            return await interaction.response.send_message("Use a duration from 1s to 365d, such as 1h30m.", ephemeral=True)
        ends = int(clock.time()) + seconds
        await interaction.response.defer(ephemeral=True)
        # Create an ordinary bot message so its button can be edited after the interaction token expires.
        post = await interaction.channel.send(
            f"🎉 **{prize}**\nWinners: {winners} · Ends <t:{ends}:R>", view=EntryButton(self.store),
            allowed_mentions=discord.AllowedMentions.none())
        self.store.create(post.id, interaction.guild_id, post.channel.id, prize, ends, winners)
        await interaction.followup.send(f"Giveaway created: {post.jump_url}\nMessage ID: `{post.id}`")

    def lookup(self, interaction, msg_id):
        if not msg_id.isascii() or not msg_id.isdigit() or len(msg_id) > 19 or int(msg_id) >= 2**63:
            return None
        return self.store.get(int(msg_id), interaction.guild_id)

    @gw.command(name="end", description="End a giveaway now and draw its winners")
    async def end(self, interaction: discord.Interaction, msg_id: str):
        row = self.lookup(interaction, msg_id)
        result = self.store.draw(row["id"], interaction.guild_id) if row else "Unknown giveaway."
        await interaction.response.send_message(result or "Ended. The giveaway post will show the draw.", ephemeral=True)

    @gw.command(name="reroll", description="Draw fresh winners from the remaining entrants")
    async def reroll(self, interaction: discord.Interaction, winners: app_commands.Range[int, 1, 50], msg_id: str):
        row = self.lookup(interaction, msg_id)
        result = self.store.draw(row["id"], interaction.guild_id, winners) if row else "Unknown giveaway."
        await interaction.response.send_message(result or "Redrawn. The giveaway post will show the new winners.", ephemeral=True)

    @gw.command(name="list", description="Show the participants in a giveaway")
    async def participants(self, interaction: discord.Interaction, msg_id: str):
        row = self.lookup(interaction, msg_id)
        if not row:
            return await interaction.response.send_message("Unknown giveaway.", ephemeral=True)
        ids = [str(r[0]) for r in self.store.db.execute(
            "SELECT member FROM giveaway_entries WHERE giveaway=? ORDER BY member", (row["id"],))]
        summary = f"{len(ids)} participants"
        if len(ids) <= 75:
            return await interaction.response.send_message(summary + "\n" + ", ".join(f"<@{i}>" for i in ids),
                                                          ephemeral=True, allowed_mentions=discord.AllowedMentions.none())
        file = discord.File(io.BytesIO("\n".join(ids).encode()), filename=f"participants-{msg_id}.txt")
        await interaction.response.send_message(summary, file=file, ephemeral=True)


async def setup(bot):
    await bot.add_cog(GiveawayCog(bot))
