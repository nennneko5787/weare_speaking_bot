import os

import discord
import dotenv
from discord.ext import commands

dotenv.load_dotenv()

bot = commands.Bot("ketsu#", help_command=None, intents=discord.Intents.default())


@bot.command()
@commands.is_owner()
async def sync(ctx: commands.Context):
    await bot.tree.sync()
    await ctx.reply("OK")


@bot.event
async def setup_hook():
    await bot.load_extension("cogs.weare")


if __name__ == "__main__":
    bot.run(os.getenv("discord") or "")
