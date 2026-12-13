import discord
from discord.ext import commands

class help_bot(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.embedorange = 0xeab148
    @commands.Cog.listener()
    async def on_rdy(self):
        sentmsg = []
        for guild in self.bot.guilds:
            channel = guild.text_channels[0]
            sentmsg.append(channel)
        helloEmbed = discord.Embed(title="Дарова!", description="""
            Привет, я нелегал, ты можешь спокойно вызвать мои команды через **`'-'`**. В случае чего **`-help`** для того чтобы вызвать список.""",
            colour=self.embedorange
            )
        for channel in sentmsg:
            await channel.send(embed = helloEmbed)
    @commands.command(name="help", aliases=["HELP", "Help", "Помощь", "Хелп"], help="Дает базовую информацию о командах")
    async def help_TR(self, context):
        helpCog = self.bot.get_cog('help_bot')
        musicCog = self.bot.get_cog('ComBot')
        opGGCog = self.bot.get_cog('Op_GG_Cog')
        commands = helpCog.get_commands() + musicCog.get_commands() + opGGCog.get_commands()

        commandsDesc = ""

        for c in commands:
            msg = c.help
            commandsDesc += f"**`-{c.name}`** {msg}\n"
        commandsEmbed = discord.Embed(
            title= "Commands list",
            description=commandsDesc,
            colour=self.embedorange
        )
        await context.send(embed = commandsEmbed)
async def setup(bot):
    try:
        print("Loadin help command")
        await bot.add_cog(help_bot(bot))
        print("Loaded help command")
    except Exception as e:
        print(f"error: {e}")
        raise e