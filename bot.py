import discord
from discord.ext import commands
from dotenv import load_dotenv
import os

load_dotenv()

# Initialize the bot with intents
intents = discord.Intents.default()
intents.message_content = True

extensions_list = [f[:-3] for f in os.listdir("./cogs") if f.endswith(".py")]

class MyBot(commands.Bot):
    async def setup_hook(self):
        try:
            await bot.load_extension('jishaku')
        except discord.ext.commands.ExtensionAlreadyLoaded:
            await bot.reload_extension('jishaku')
        for ext in extensions_list:
            try:
                await bot.load_extension(f'cogs.{ext}')
            except discord.ext.commands.ExtensionAlreadyLoaded:
                await bot.reload_extension(f'cogs.{ext}')

    async def get_context(self, message, *args, **kwargs):
        return await super().get_context(message, *args, **kwargs)
    
bot = MyBot(
    command_prefix=commands.when_mentioned_or('!sp'),
    intents=intents,
    allowed_mentions=discord.AllowedMentions(replied_user=False, everyone=False),
    help_command=None
)

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user}')

if __name__ == "__main__":
    # Run the bot
    bot.run(os.getenv("DISCORD_BOT_TOKEN"))