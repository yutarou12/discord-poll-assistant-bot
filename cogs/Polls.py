import discord
from discord.ext import commands
from discord import Optional, app_commands

class Polls(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.ctx_cmd_end_poll = app_commands.ContextMenu(name="End Poll", callback=self.end_poll)
        self.ctx_cmd_copy_poll = app_commands.ContextMenu(name="Copy Poll", callback=self.copy_poll)
        self.ctx_cmd_copy_poll.error(self.copy_poll_error)
        self.bot.tree.add_command(self.ctx_cmd_end_poll)
        self.bot.tree.add_command(self.ctx_cmd_copy_poll)

    def cooldown_for_everyone(interaction: discord.Interaction) -> Optional[app_commands.Cooldown]:
        return app_commands.Cooldown(1, 5*60.0)

    async def end_poll(self, interaction: discord.Interaction, message: discord.Message):
        if message.poll:
            poll = message.poll
            await poll.end()
            return await interaction.response.send_message("投票を強制終了しました。", ephemeral=True)
        else:
            return await interaction.response.send_message("選択したメッセージには投票が含まれていません。", ephemeral=True)
        
    @app_commands.checks.dynamic_cooldown(cooldown_for_everyone)
    async def copy_poll(self, interaction: discord.Interaction, message: discord.Message):
        if message.poll:
            poll = message.poll
            new_poll = poll.copy()

            await interaction.channel.send(poll=new_poll)
            return await interaction.response.send_message("投票をコピーしました！", ephemeral=True)
        else:
            return await interaction.response.send_message("選択したメッセージには投票が含まれていません。", ephemeral=True)
        
    async def copy_poll_error(self, interaction: discord.Interaction, error):
        if isinstance(error, app_commands.CommandOnCooldown):
            retry_after = int(error.retry_after)
            return await interaction.response.send_message(f"このコマンドはクールダウン中です。{retry_after}秒後に再試行してください。", ephemeral=True)
        
    @commands.Cog.listener()
    async def on_ready(self):
        print("PollCopier cog is ready.")
        
    @app_commands.command(name="poll-end", description="End an active poll by message ID.")
    @app_commands.describe(message_id="メッセージID")
    @app_commands.describe(all_channels="すべてのチャンネルでメッセージを検索します。")
    async def cmd_end_poll(self, interaction: discord.Interaction, message_id: str, all_channels: bool = False):
        message_id_int = int(message_id)
        if all_channels:
            for ch in interaction.guild.text_channels:
                try:
                    message = await ch.fetch_message(message_id_int)
                    if message.poll:
                        poll = message.poll
                        await poll.end()
                        return await interaction.response.send_message("投票を強制終了しました。", ephemeral=True)
                except (discord.NotFound, discord.Forbidden):
                    continue
            return await interaction.response.send_message("指定したメッセージが見つかりません。", ephemeral=True)
        else:
            try:
                channel = interaction.channel
                message = await channel.fetch_message(message_id_int)
                if message.poll:
                    poll = message.poll
                    await poll.end()
                    return await interaction.response.send_message("投票を強制終了しました。", ephemeral=True)
                else:
                    return await interaction.response.send_message("指定したメッセージには投票が含まれていません。", ephemeral=True)
            except ValueError:
                return await interaction.response.send_message("無効なメッセージIDです。", ephemeral=True)
            except discord.NotFound:
                return await interaction.response.send_message("指定したメッセージが見つかりません。", ephemeral=True)
            except discord.Forbidden:
                return await interaction.response.send_message("メッセージを取得する権限がありません。", ephemeral=True)
            except Exception as e:
                return await interaction.response.send_message(f"エラーが発生しました: {e}", ephemeral=True)


async def setup(bot):
    await bot.add_cog(Polls(bot))