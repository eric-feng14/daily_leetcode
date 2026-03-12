import discord
import os
from dotenv import load_dotenv
from discord.ext import tasks, commands
import requests
import datetime

#Load environment variables
load_dotenv()

# --- YOUR DETAILS GO HERE ---
TOKEN = os.getenv('TOKEN')
CHANNEL_ID = int(os.getenv('CHANNEL_ID'))  # Right-click your new channel > Copy ID
# Set the time you want the problem to post (24-hour format)
# This example is 9:30 AM
POST_TIME = datetime.time(hour=9, minute=30) 

class LeetBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True 
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        self.daily_post.start()

    async def on_ready(self):
        print(f'✅ {self.user} is online!')
        print(f'📅 Scheduled for: {POST_TIME}')

    # --- THE FETCHING LOGIC ---
    def get_leetcode_daily(self):
        url = "https://leetcode.com/graphql"
        query = {
            "query": """
            query questionOfToday {
                activeDailyCodingChallengeQuestion {
                    link
                    question {
                        title
                        difficulty
                    }
                }
            }
            """
        }
        try:
            response = requests.post(url, json=query).json()
            data = response['data']['activeDailyCodingChallengeQuestion']
            return {
                "title": data['question']['title'],
                "link": data['link'],
                "difficulty": data['question']['difficulty']
            }
        except Exception as e:
            print(f"Error: {e}")
            return None

    # --- THE SCHEDULED TASK ---
    @tasks.loop(time=POST_TIME)
    async def daily_post(self):
        channel = self.get_channel(CHANNEL_ID)
        if channel:
            await self.send_daily_embed(channel)

    # --- HELPER TO SEND THE EMBED ---
    async def send_daily_embed(self, ctx_or_channel):
        problem = self.get_leetcode_daily()
        if problem:
            embed = discord.Embed(
                title=f"🚀 Daily LeetCode: {problem['title']}",
                url=f"https://leetcode.com{problem['link']}",
                description=f"**Difficulty:** {problem['difficulty']}",
                color=discord.Color.blue()
            )
            embed.set_footer(text="Consistency is TOKEN! Solve it and stay sharp.")
            await ctx_or_channel.send(content="Here is today's challenge:", embed=embed)
        else:
            await ctx_or_channel.send("Failed to fetch today's problem. Check the console.")

bot = LeetBot()

# --- NEW TEST COMMAND ---
@bot.command(name="test")
async def test(ctx):
    """Manually triggers the LeetCode post for testing."""
    await ctx.send("Running manual test...")
    await bot.send_daily_embed(ctx)

bot.run(TOKEN)