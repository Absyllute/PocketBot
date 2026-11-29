# Running PocketBot

Use a Python virtual environment. From the repository root, install the pinned dependencies with `python -m pip install -r requirements.txt`.

## Install the Rust backend

The bot imports the native Python extension `bot_backend` at startup. With a Rust toolchain supporting edition 2024 installed, run the following inside the active Python environment.

```sh
(cd rusty-core && maturin develop --release)
python -c "import bot_backend"
```

For Linux x86-64 with CPython 3.13, the **Build PocketBot backend** GitHub Actions workflow builds a wheel on Ubuntu 24.04. After a successful run, download its artifact, extract it, and install the wheel with `python -m pip install /path/to/package.whl`.

## Connect Discord

1. Copy `.env.example` to `.env`. Set `BOT_TOKEN` to the application's bot token and `DEV_GUILD_ID` to the Discord server ID where slash commands should appear.
2. Enable **Message Content Intent** in the Discord Developer Portal. Install the application in the server with the bot and application command scopes. For modmail, grant Manage Channels, Manage Roles, View Channels, and Send Messages. Give the bot Attach Files in channels used for giveaway participant exports.
3. From the repository root, run `python src/main.py`. Look for the synced-command count and login message. As a server administrator, run `/modrole add` for the staff role.
4. Keep the working directory and `prod.db` on persistent storage. This database holds server settings, active ticket routing, giveaway entries, and draw results.
