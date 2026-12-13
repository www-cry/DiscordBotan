import discord
from discord.ext import commands # the find_user
from opgg.opgg import OPGG # for search functions basically
from opgg.params import By # this one is needed to get LOL character name by ID in the object
import random # for random picking the gifs
class Op_GG_Cog(commands.Cog):
    # this one is used for trolling ppl based on their league rank, here u can do whatever u want :)
    async def send_react_gif(self, context, targettier):
            matchText = str(targettier).strip().upper()
            print(f"[DEBUG] the matchText is: {matchText}")
            listForMaster = ["https://myanimelist.net/manga/62795/Tomodachi_Game", "https://myanimelist.net/manga/96371/Youkoso_Jitsuryoku_Shijou_Shugi_no_Kyoushitsu_e",
                             "https://myanimelist.net/manga/12982/Usogui", "https://myanimelist.net/manga/1649/Liar_Game",
                             "https://www.anime-planet.com/manga/regressor-instruction-manual", 
                             "https://www.anime-planet.com/manga/how-to-live-as-a-villain",
                             "https://myanimelist.net/manga/21/Death_Note"]
            match matchText:
                case "IRON" | "BRONZE" | "SILVER" | "GOLD":
                    await context.send("Imagine lookin at the map bro...")
                case "PLATINUM" | "EMERALD" | "DIAMOND":
                    await context.send("https://www.youtube.com/@DarthZak")
                case "MASTER" | "GRANDMASTER" | "CHALLENGER":
                    chosen = random.choice(listForMaster) if listForMaster else "https://myanimelist.net/manga/62795/Tomodachi_Game"
                    await context.send(chosen)
    def __init__(self, bot):
        self.bot = bot
        self.embedlightblue = 0xadd8e6
        self.sentmsgforServer = []
        self.sentmsgforign = []
        self.opgg = OPGG()
    @commands.Cog.listener()
    async def on_ready(self):
        for guild in self.bot.guilds:
            channel = guild.text_channels[0]
            self.sentmsgforServer.append(channel)
            self.sentmsgforign.append(channel)
    @commands.command(name="OPGG_Check", aliases= ["найди", "check", "профиль"], help="Ищет пользователя в оп гг")
    
    async def find_user(self, context):
        print("find_user procced")
        serverlist = ["EUW", "NA", "RU", "KR", "OCE", "EUNE"]
        await context.send("Какой сервер?")
        await context.send(f"EUW\nNA\nRU\nKR\nOCE\nEUNE\n")
        def check_msg(m):
            return m.author == context.author and m.channel == context.channel
        try:
                self.sentmsgforServer = await self.bot.wait_for("message", check=check_msg, timeout = 30.0)
                match = self.sentmsgforServer.content.strip().upper()
                if match not in serverlist:
                    await context.send("Такого сервера нет или забыли добавить")
                    return
                else:
                    await context.send(f"выбранный сервак:{match}")
        except Exception as e:
                print(f"[DEBUG] problem in OP_GG_COG, server select: {e}")
        # in theory it can work without the tag but then result is undefined
        OpGgEmbed = discord.Embed(title="Введи примерно так:", description="Faker#Ebir", colour=self.embedlightblue)
        await context.send(embed=OpGgEmbed)
        def check_msg(m):
            return m.author == context.author and m.channel == context.channel
        try:
            self.sentmsgforign = await self.bot.wait_for("message", check=check_msg, timeout = 30.0)
        except Exception as e:
            await context.send(f"[DEBUG] problem in OP_GG_COG, check_msg function {e}")

        # this one needs to be explained:
        # the Ign was stripped because of the way it was reading the IGN, is strip removable? Somewhat, yes
        # the StrippedServer isn't advised to be touched, cuz for the Region it usually takes the names of the servers in CAPS:
        # NA, EUW, RU, OCE, EUNE, KR etc etc
        StrippedIgn = self.sentmsgforign.content.strip()
        StrippedServer = self.sentmsgforServer.content.strip().upper()
        new_result = await self.opgg.search_async(StrippedIgn, StrippedServer)

        if new_result == "[]":
             await context.send("couldn't find the guy sry")
        
        obj = new_result[0]
        v = await self.opgg.get_summoner_async(obj)
        # pulling the summoner data from the v object
        TargetLevel = v.level
        TargetStatList = v.league_stats
        TargetTier = TargetStatList[0].tier_info.tier
        TargetDivision = TargetStatList[0].tier_info.division
        TargetLP = TargetStatList[0].tier_info.lp
        TargetSumIcon = obj.summoner.profile_image_url
        TargetMostMasteryCharacters = v.most_champions
        TopCharStats = TargetMostMasteryCharacters.champion_stats[0]
        TopCharWins = TopCharStats.win
        TopCharLoses = TopCharStats.lose
        TopCharWR = TopCharStats.winrate
        TopCharID = TopCharStats.id
        TopCharNNAME = await self.opgg.get_champion_by_async(By.ID, TopCharID)
        TopCharName = TopCharNNAME.name

        # creating the embed message with the users stats
        TargetEmbed = discord.Embed(title=f"Данные призывателя {v.game_name}:", colour= self.embedlightblue)
        TargetEmbed.add_field(name="\u200b" , value=f"Уровень: {TargetLevel}", inline=False)
        TargetEmbed.add_field(name="\u200b", value=f"Ранг: {TargetTier} {TargetDivision} {TargetLP} лп", inline=False)
        TargetEmbed.add_field(name="\u200b", value=f"**Самый наигранный герой** **{TopCharName}**\n**Побед** {TopCharWins} **Поражений** {TopCharLoses}\n**Винрейт:** {TopCharWR}%")

        if TargetEmbed:
            TargetEmbed.set_thumbnail(url=TargetSumIcon)
        await context.send(embed=TargetEmbed)
        await self.send_react_gif(context, TargetTier)
        # those were used to track the variables
        print(f"Level: {TargetLevel}")
        print(f"Stats: {TopCharStats}")
        print(f"Top char wins: {TopCharWins}")
        print(f"Top char loses: {TopCharLoses}")
        print(f"Target sum Icon: {TargetSumIcon}")
        
async def setup(bot):
    try:
        print("Loadin op.gg module")
        await bot.add_cog(Op_GG_Cog(bot))
        print("Loaded op.gg module")
    except Exception as e:
        print(f"error with op.gg module: {e}")
        raise e