# Repository Guidelines

## Project structure

Start at `src/main.py` when changing command registration. The startup hook explicitly loads each cog, copies the global application commands to the guild selected by `DEV_GUILD_ID`, and syncs that guild. Add new extensions to this hook for their commands and listeners to become active. The existing support cog owns log uploads. The modmail cog handles private support conversations.

Keep changes to the native Python interface consistent across the functions in `rusty-core/src`, their registration in `rusty-core/src/lib.rs`, and the declarations in `rusty-core/bot_backend.pyi`. The bot initializes the native database before loading its extensions. Both the native backend and modmail open `prod.db` relative to the working directory. Use the same working directory across restarts to retain moderator roles, server configuration, and active tickets.

## Development commands

Install the pinned Python packages with `python -m pip install -r requirements.txt`. From an activated virtual environment, run `maturin develop` inside `rusty-core` to build and install the native module. Return to the repository root and run `python src/main.py` with the settings listed in `.env.example`.

## Support changes

Edit ticket labels and guide matching in `src/utils/support_guides.py`. Keep the choice list and guide lookup backed by the same topic table. Staff replies are explicit application commands. Keep ordinary staff-channel messages private when changing the relay. Use the persisted channel ID to identify the conversation after restart.
