# Running a giveaway

A moderator or administrator can start a giveaway in the channel where members should see it. For a two-day giveaway with three winners, use `/gw create winners:3 time:2d prize:VIP role`. PocketBot returns the announcement link and message ID privately. Keep that ID for the commands below.

Members click **Enter giveaway** on the announcement. Each member gets one entry. The bot stores entries in `prod.db` and checks for expired giveaways every ten seconds. Once the deadline passes, the entry button stops accepting entries, even if the bot has yet to update the post.

| Staff command | Result |
| --- | --- |
| `/gw list msg_id:<id>` | See participants privately. Lists of more than 75 are delivered as a text file. |
| `/gw end msg_id:<id>` | Close entries early and draw winners. The announcement updates with the result. |
| `/gw reroll winners:1 msg_id:<id>` | Draw from entrants who have never won this giveaway. The announcement shows the latest draw. |

Choose 1–50 winners and a duration from one second to 365 days. Combined durations such as `1d12h` work. If fewer eligible entrants remain than the requested winner count, all remaining eligible entrants win. Staff arrange prize delivery.
