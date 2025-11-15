import discord
from discord.ext import commands
import asyncio
from datetime import datetime, timedelta, timezone

class PollNotice(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.poll_notice_enabled_guilds = set()  # 投票通知が有効なギルドのIDを格納するセット
    
    async def poll_expiration_notifier(self, poll, channel):
        now = datetime.now(timezone.utc)
        time_until_notification = (poll.expires_at - timedelta(minutes=30)) - now

        if time_until_notification.total_seconds() > 0:
            await asyncio.sleep(time_until_notification.total_seconds())
            asyncio.all_tasks

        await channel.send(f"投票『{poll.question}』があと30分で終了します！")

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.guild is None:
            return  # DMの場合は無視
        
        if message.guild.id not in self.poll_notice_enabled_guilds:
            return  # 投票通知が有効でないギルドの場合は無視
        
        if not message.poll:
            return
        
        poll = message.poll

        # Start the notifier task
        self.bot.loop.create_task(self.poll_expiration_notifier(poll, message.channel))
        
async def setup(bot):
    await bot.add_cog(PollNotice(bot))