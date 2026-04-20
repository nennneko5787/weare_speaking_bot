import asyncio
import traceback
from typing import Optional

import discord
import yt_dlp
from discord import app_commands
from discord.ext import commands

ytdl = yt_dlp.YoutubeDL(
    {
        "format": "bestaudio/best",
        "outtmpl": "%(extractor)s-%(id)s-%(title)s.%(ext)s",
        "restrictfilenames": True,
        "noplaylist": True,
        "nocheckcertificate": True,
        "ignoreerrors": False,
        "logtostderr": False,
        "quiet": True,
        "no_warnings": True,
        "default_search": "auto",
        "source_address": "0.0.0.0",  # bind to ipv4 since ipv6 addresses cause issues sometimes
    }
)


class WeAreCog(commands.Cog):
    """The description for WeAreCog goes here."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.Cog.listener("on_voice_state_update")
    async def onVoiceStateUpdate(
        self,
        member: discord.Member,
        before: discord.VoiceState,
        after: discord.VoiceState,
    ):
        if not member.guild.me.voice:
            return
        if not member.guild.me.voice.channel:
            return
        if not member.guild.voice_client:
            return
        if not isinstance(member.guild.voice_client, discord.VoiceClient):
            return
        if not after.channel:
            return

        if after.channel.id == member.guild.me.voice.channel.id:
            info = await asyncio.to_thread(
                ytdl.extract_info,
                "https://www.youtube.com/watch?v=HB4iNVa746E",
                download=False,
            )
            source = discord.FFmpegPCMAudio(info["url"], options="-vn")
            if not member.guild.voice_client.is_playing():
                member.guild.voice_client.play(source)

    @app_commands.command(
        name="join", description="このボットをボイスチャンネルに接続させます。"
    )
    @app_commands.rename(_channel="接続先チャンネル")
    @app_commands.describe(
        _channel="指定すると、いまいるのとはちがうチャンネルに接続させられます。"
    )
    async def joinCommand(
        self,
        interaction: discord.Interaction,
        _channel: Optional[discord.VoiceChannel] = None,
    ):
        if not interaction.guild:
            return await interaction.response.send_message(
                embed=discord.Embed(
                    title="エラーが発生しました",
                    description="どこで実行してるんだよ😅",
                    color=discord.Color.red(),
                ),
                ephemeral=True,
            )

        if not isinstance(interaction.user, discord.Member):
            return await interaction.response.send_message(
                embed=discord.Embed(
                    title="エラーが発生しました",
                    description="どこで実行してるんだよ😅",
                    color=discord.Color.red(),
                ),
                ephemeral=True,
            )

        if interaction.guild.me.voice:
            return await interaction.response.send_message(
                embed=discord.Embed(
                    title="エラーが発生しました",
                    description="既に別のチャンネルで実行されているようです。\n切断するには`/quit`コマンドを実行してください。",
                    color=discord.Color.red(),
                ),
                ephemeral=True,
            )

        channel = _channel or (
            interaction.user.voice.channel if interaction.user.voice else None
        )
        if not channel:
            return await interaction.response.send_message(
                embed=discord.Embed(
                    title="エラーが発生しました",
                    description="あなたはボイスチャンネルに接続していない、またはチャンネルを指定していません。",
                    color=discord.Color.red(),
                ),
                ephemeral=True,
            )

        await interaction.response.defer()

        try:
            await channel.connect(self_deaf=True)
        except Exception:
            traceback.print_exc()
            return await interaction.followup.send(
                embed=discord.Embed(
                    title="エラーが発生しました",
                    description="ｽﾞﾓﾓｴﾗｰ! ねんねこに報告してください",
                    color=discord.Color.red(),
                ),
                ephemeral=True,
            )

        await interaction.followup.send(
            embed=discord.Embed(
                title="接続しました！",
                description=f"接続先チャンネル: {channel.mention}\n-# ありったけの 夢を～ ケツアクメ～",
                color=discord.Color.green(),
            ),
            ephemeral=True,
        )

    @app_commands.command(
        name="quit", description="ボットをボイスチャンネルから切断させます。"
    )
    async def quitCommand(
        self,
        interaction: discord.Interaction,
    ):
        if not interaction.guild:
            return await interaction.response.send_message(
                embed=discord.Embed(
                    title="エラーが発生しました",
                    description="どこで実行してるんだよ😅",
                    color=discord.Color.red(),
                ),
                ephemeral=True,
            )

        if not isinstance(interaction.user, discord.Member):
            return await interaction.response.send_message(
                embed=discord.Embed(
                    title="エラーが発生しました",
                    description="どこで実行してるんだよ😅",
                    color=discord.Color.red(),
                ),
                ephemeral=True,
            )

        if not interaction.guild.voice_client:
            return await interaction.response.send_message(
                embed=discord.Embed(
                    title="エラーが発生しました",
                    description="ボットはボイスチャンネルに接続していません。",
                    color=discord.Color.red(),
                ),
                ephemeral=True,
            )

        if not interaction.user.voice:
            return await interaction.response.send_message(
                embed=discord.Embed(
                    title="エラーが発生しました",
                    description="あなたはボイスチャンネルに接続していません。",
                    color=discord.Color.red(),
                ),
                ephemeral=True,
            )

        await interaction.response.defer()

        try:
            await interaction.guild.voice_client.disconnect(force=False)
        except Exception:
            traceback.print_exc()
            return await interaction.followup.send(
                embed=discord.Embed(
                    title="エラーが発生しました",
                    description="ｽﾞﾓﾓｴﾗｰ! ねんねこに報告してください",
                    color=discord.Color.red(),
                ),
                ephemeral=True,
            )

        await interaction.followup.send(
            embed=discord.Embed(
                title="切断しました。",
                description="ご利用ありがとうございました。\n-# ありったけの 夢を～ ケツアクメ～",
                color=discord.Color.green(),
            ),
            ephemeral=True,
        )


async def setup(bot: commands.Bot):
    await bot.add_cog(WeAreCog(bot))
