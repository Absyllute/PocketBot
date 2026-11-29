import re
import sqlite3
from random import SystemRandom


def duration(value):
    units = {"s": 1, "m": 60, "h": 3600, "d": 86400, "w": 604800}
    value = value.strip().lower()
    if not re.fullmatch(r"(?:[0-9]{1,8}[smhdw]\s*)+", value):
        return 0
    seconds = sum(int(n) * units[u] for n, u in re.findall(r"([0-9]+)([smhdw])", value))
    return seconds if seconds <= 365 * 86400 else 0


class Giveaways:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS giveaways (
                id INTEGER PRIMARY KEY, guild INTEGER, channel INTEGER, prize TEXT,
                ends INTEGER, count INTEGER, result TEXT, pending INTEGER DEFAULT 0);
            CREATE TABLE IF NOT EXISTS giveaway_entries (
                giveaway INTEGER, member INTEGER, won INTEGER DEFAULT 0,
                PRIMARY KEY (giveaway, member));
        """)

    def create(self, mid, guild, channel, prize, ends, count):
        with self.db:
            self.db.execute("INSERT INTO giveaways(id,guild,channel,prize,ends,count) VALUES(?,?,?,?,?,?)",
                            (mid, guild, channel, prize, ends, count))

    def get(self, mid, guild):
        return self.db.execute("SELECT * FROM giveaways WHERE id=? AND guild=?", (mid, guild)).fetchone()

    def enter(self, mid, guild, member, now):
        with self.db:
            row = self.get(mid, guild)
            if not row or row["ends"] <= now or row["result"] is not None:
                return "Entries are closed."
            added = self.db.execute("INSERT OR IGNORE INTO giveaway_entries(giveaway,member) VALUES(?,?)",
                                    (mid, member)).rowcount
            return "You’re entered!" if added else "You’re already entered."

    def draw(self, mid, guild, count=None):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row = self.get(mid, guild)
            if not row:
                return "Unknown giveaway."
            if count is None and row["result"] is not None:
                return "This giveaway has ended."
            if count is not None and row["result"] is None:
                return "End the giveaway before rerolling."
            eligible = [r[0] for r in self.db.execute(
                "SELECT member FROM giveaway_entries WHERE giveaway=? AND won=0", (mid,))]
            if not eligible and count is not None:
                return "Everyone who entered has already won."
            winners = SystemRandom().sample(eligible, min(count or row["count"], len(eligible)))
            self.db.executemany("UPDATE giveaway_entries SET won=1 WHERE giveaway=? AND member=?",
                                [(mid, uid) for uid in winners])
            self.db.execute("UPDATE giveaways SET result=?, pending=1 WHERE id=?",
                            (", ".join(f"<@{uid}>" for uid in winners) or "No entries", mid))
