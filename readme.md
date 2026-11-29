# PocketBot

## Everything you need to run a Minecraft discord server

## Dev environment

You will need discord.py v2.7.1+, python-dotenv v1.2.3, mcstatus 14.1.0

## Modmail

Set BOT_TOKEN and DEV_GUILD_ID in .env, enable the Message Content intent, and give
the bot Manage Channels, Manage Roles, View Channels, and Send Messages in the
support server. Register staff roles with /modrole add. New ticket channels grant
those roles access. Administrators can also handle tickets.

Members use /modmail open, select a topic, and describe the issue privately.
Follow-up DMs and attachment links appear in the ticket channel. Staff use
/modmail reply for member-facing messages and /modmail close to end the
conversation. Ordinary channel messages are staff notes. Closed channels retain
the transcript until staff delete them. Keep prod.db on persistent storage.

The bot checks the official PocketHost blog at startup and every six hours.
Technical tickets link to a matching article when available, with a topic-specific
landing page as a fallback. Moderation reports go directly to staff.

## Documentation

- [Set up PocketBot and install the Rust backend](docs/SETUP.md)
- [Create giveaways, check entries, and reroll winners](docs/GIVEAWAYS.md)
