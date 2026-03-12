# daily_leetcode

A Discord bot that reminds your server to complete the [LeetCode Daily Challenge](https://leetcode.com/problemset/) every day at **9:30 AM** (configurable timezone).

Each morning the bot fetches the current daily problem from LeetCode and posts a rich embed with the problem title, difficulty, and a direct link.

---

## Requirements

- Python 3.9+
- A Discord bot token ([Discord Developer Portal](https://discord.com/developers/applications))
- The channel ID where you want reminders posted

## Setup

1. **Clone the repository**

   ```bash
   git clone https://github.com/eric-feng14/daily_leetcode.git
   cd daily_leetcode
   ```

2. **Create and activate a virtual environment** (optional but recommended)

   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**

   Copy `.env.example` to `.env` and fill in your values:

   ```bash
   cp .env.example .env
   ```

   | Variable          | Required | Default            | Description                                   |
   |-------------------|----------|--------------------|-----------------------------------------------|
   | `DISCORD_TOKEN`   | ✅       | —                  | Your Discord bot token                        |
   | `CHANNEL_ID`      | ✅       | —                  | ID of the channel to post reminders in        |
   | `REMINDER_HOUR`   | ❌       | `9`                | Hour (24-hour) to send the reminder           |
   | `REMINDER_MINUTE` | ❌       | `30`               | Minute to send the reminder                   |
   | `TIMEZONE`        | ❌       | `America/New_York` | IANA timezone string (e.g. `America/Chicago`) |

5. **Invite the bot to your server**

   In the Discord Developer Portal, create an OAuth2 URL with the `bot` scope and `Send Messages` / `Embed Links` permissions, then visit the URL to add the bot to your server.

6. **Run the bot**

   ```bash
   python bot.py
   ```

   The bot will log in, start the scheduler, and post a reminder every day at the configured time.

---

## How it works

- On startup the bot registers a cron job (via **APScheduler**) that fires daily at `REMINDER_HOUR:REMINDER_MINUTE` in the chosen timezone.
- At that time it queries the [LeetCode GraphQL API](https://leetcode.com/graphql) to get the current daily challenge title, difficulty, and link.
- It posts a Discord embed to `CHANNEL_ID` with the problem details and an encouraging message.
- If the API is unreachable the bot still posts a reminder with a link to the LeetCode problem set.
