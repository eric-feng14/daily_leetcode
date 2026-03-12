import asyncio
import os
import logging
import requests
import discord
from discord.ext import commands
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")

_raw_channel_id = os.getenv("CHANNEL_ID", "")
if not _raw_channel_id.strip().lstrip("-").isdigit():
    raise ValueError(
        "CHANNEL_ID environment variable is not set or is not a valid integer."
    )
CHANNEL_ID = int(_raw_channel_id)

REMINDER_HOUR = int(os.getenv("REMINDER_HOUR", "9"))
REMINDER_MINUTE = int(os.getenv("REMINDER_MINUTE", "30"))
TIMEZONE = os.getenv("TIMEZONE", "America/New_York")

LEETCODE_GRAPHQL_URL = "https://leetcode.com/graphql"
LEETCODE_DAILY_QUERY = """
query questionOfToday {
    activeDailyCodingChallengeQuestion {
        date
        link
        question {
            title
            difficulty
        }
    }
}
"""


def fetch_daily_challenge():
    """Fetch today's LeetCode daily challenge via the GraphQL API."""
    try:
        response = requests.post(
            LEETCODE_GRAPHQL_URL,
            json={"query": LEETCODE_DAILY_QUERY},
            headers={"Content-Type": "application/json"},
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()
        challenge = data["data"]["activeDailyCodingChallengeQuestion"]
        title = challenge["question"]["title"]
        difficulty = challenge["question"]["difficulty"]
        link = f"https://leetcode.com{challenge['link']}"
        return title, difficulty, link
    except Exception as exc:
        logger.warning("Could not fetch daily challenge: %s", exc)
        return None, None, "https://leetcode.com/problemset/"


intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)
scheduler = AsyncIOScheduler(timezone=TIMEZONE)


async def send_daily_reminder():
    channel = bot.get_channel(CHANNEL_ID)
    if channel is None:
        logger.error("Channel %s not found.", CHANNEL_ID)
        return

    title, difficulty, link = await asyncio.to_thread(fetch_daily_challenge)

    if title:
        embed = discord.Embed(
            title="🧩 Daily LeetCode Challenge",
            description=(
                f"**[{title}]({link})**\n\n"
                f"Difficulty: **{difficulty}**\n\n"
                "Good luck! 💪 Don't forget to complete today's challenge!"
            ),
            color=discord.Color.orange(),
        )
    else:
        embed = discord.Embed(
            title="🧩 Daily LeetCode Challenge",
            description=(
                f"Time to solve today's [Daily LeetCode Challenge]({link})!\n\n"
                "Good luck! 💪"
            ),
            color=discord.Color.orange(),
        )

    await channel.send(embed=embed)
    logger.info("Daily reminder sent to channel %s.", CHANNEL_ID)


@bot.event
async def on_ready():
    logger.info("Logged in as %s (ID: %s)", bot.user, bot.user.id)
    scheduler.add_job(
        send_daily_reminder,
        CronTrigger(hour=REMINDER_HOUR, minute=REMINDER_MINUTE, timezone=TIMEZONE),
    )
    scheduler.start()
    logger.info(
        "Scheduler started — reminders will fire at %02d:%02d (%s).",
        REMINDER_HOUR,
        REMINDER_MINUTE,
        TIMEZONE,
    )


if __name__ == "__main__":
    if not DISCORD_TOKEN:
        raise ValueError("DISCORD_TOKEN environment variable is not set.")
    bot.run(DISCORD_TOKEN)
