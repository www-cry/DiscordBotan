import discord
import random
from discord.ext import commands
import re
# adding trigger words and attaching gifs
# The reason for gifs is simply the url links seemed quite unsafe cuz u can't rly control if it's gonna be valid or not
SixSevewords = ["67", "six seven", "сикс севен", "шесть семь"]
SixSevengifs = ["src/ForReact/SixSevenGif/67Gif1.gif", "src/ForReact/SixSevenGif/67Gif2.gif", "src/ForReact/SixSevenGif/67Gif3.gif"]
YamatoWords = ["ninja tabi", "nidalee"]
YamatoLinks = ["https://youtu.be/Qibi0IgpH8k", "https://www.youtube.com/shorts/STylR99-Ys4?feature=share"]


class botReact(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.embedRed = 0xdf1141
    @commands.Cog.listener()
    async def on_ready(self):
        print("on_rdy!")
# on new member joinin the server
    async def on_member_join(self, member):
         print(f'new body called {member.name} arrives!')
# whenever someone prints a message it scans it in words var
    @commands.Cog.listener()
    async def on_message(self, message):
        
        if message.author.bot or not message.content:
            return
        
        words = message.content.lower().split()
# those blocks are self-repetative
# if there are any words found separately in the message it just sends a message and then attaches a
# random GIF from it's allocated folder

        text = " ".join(words)
        if any(re.search(rf"\b{re.escape(word)}\b", text) for word in SixSevewords):
            await message.channel.send(f'{message.author} is a fking freak')
            chosen_gif = random.choice(SixSevengifs)
            file = discord.File(chosen_gif)
            await message.channel.send(file = file)
            ReplyEmbed = discord.Embed(title="УБИТЬ НАХУЙ!!!", description="--->\n--->\n--->", colour=self.embedRed)
            eblanIcon = str(message.author.avatar)
            ReplyEmbed.set_thumbnail(url=eblanIcon)
            await message.channel.send(embed = ReplyEmbed)
        if any(re.search(rf"\b{re.escape(word)}\b", text) for word in YamatoWords):
            chosen_link = random.choice(YamatoLinks)
            await message.channel.send(chosen_link)

async def setup(bot):
    try:
        print("Loadin react part of the bot")
        await bot.add_cog(botReact(bot))
        print("Loaded react part of the bot")
    except Exception as e:
        print(f"error with bot react {e}")
        raise e