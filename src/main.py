## MAIN REQUIREMENTS LIST:
## [get everything from requirements.txt]
## [get Deno from the internet]
## [get FFMPEG] both ffmpeg and Deno are mandatory for the music part of the bot(and set them on PATH environment variables if they werent automatically there(can check guides on YT :) ))
## [ensure that you are using python 3.14 because on the 3.15.2 PyNaCl wasn't working and it's vital to make bot speak in vc]





import sys
print("Python executable:", sys.executable)
import discord
if not discord.opus.is_loaded():
    try:
        discord.opus._load_default()
    except Exception as e:
        print(f"Не удалось загрузить Opus:, {e}")
import os
import logging
# for debuggin, feel free to remove
logging.basicConfig(level=logging.INFO)
from discord.ext import commands
import asyncio

# importing the react and command parts of the bot from diff files
import bot_reactions
import command_bot

# dotenv is needed to parse the discord token from an .env file
from dotenv import load_dotenv

# importing the class from the file
from bot_reactions import botReact
from command_bot import ComBot
from help_bot import help_bot
from OP_GG_COG import Op_GG_Cog


load_dotenv()
token = os.getenv('discordToken')

# intents
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

# command prefix(free to change)
bot = commands.Bot(command_prefix = '-', intents=intents)
bot.remove_command('help')
@bot.event
async def on_ready():
    print(f'зашел')
    print(f"Loaded commands: {[cmd.name for cmd in bot.commands]} {bot.cogs}")
async def main():
    async with bot:
        await bot.load_extension("command_bot")
        await bot.load_extension("help_bot")
        await bot.load_extension("OP_GG_COG")
        await bot.load_extension("bot_reactions")
        await bot.start(token)

handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')

asyncio.run(main())