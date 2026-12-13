import discord
import asyncio # for async stuff
#from asyncio import run_coroutine_threadsafe
#from urllib import parse, request
import re
from discord.ext import commands
import random
import yt_dlp
#from discord.ui import Button, View
#from discord import ButtonStyle

#con't join msgs
CJV = ["Как мне к тебе подключится долбоеб?", "How the fuck am I supposed to join you?", "ur pidor ksta"]

# cog for music
class ComBot(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.reply = "" # reply msg in the kill and remove functions
        self.is_playing = {}
        self.is_paused = {} # booleans
        self.FirstPlayCalled = {} # for first-time Embed(also a boolean)
        self.musicQ = {} # Music queue and queue index
        self.QInd = {}
        self.vc = {} # voice client
        self.text_channels = {} # for play_next
        self.is_looping = {} # for looping by command / button
        self.IntForPR = 0 # the poorman's boolean picked by me for the play/resume button

        #options for YTDL(pulling vids from yt) and ffmpeg(downloading)
        #self.YTDL_OPTIONS = {  "format": "bestaudio/best",    "noplaylist": True,   }
        #self.FFMPEG_OPTIONS = {"before_options": ("-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5"),"options": "-vn",}

        # embed colors
        self.embedBlue = 0x2c76dd
        self.embedRed = 0xdf1141
        self.embedGreen = 0x0eaa51

    @commands.Cog.listener()
    async def on_ready(self):
    #resetting the variables on ready in case
        for guild in self.bot.guilds:
            id = int(guild.id)
            self.musicQ[id] = []
            self.QInd[id] = 0
            self.vc[id] = None
            self.is_paused[id] = self.is_playing[id] = self.FirstPlayCalled[id] = False
            self.IntForPR = 0
        
    @commands.Cog.listener()
    # if the music queue is dead then the bot will dc
    async def on_voice_state_update(self, member, before, after):
        id = int(member.guild.id)
        if member.id != self.bot.user.id and before.channel != None and after.channel != before.channel:
            remainingChannelMembers = before.channel.members
            if len(remainingChannelMembers) == 1 and remainingChannelMembers[0].id == self.bot.user.id and self.vc[id].is_connected():
                self.musicQ[id] = []
                self.is_playing[id] = self.is_paused[id] = False
                self.QInd[id] = 0
                await self.vc[id].disconnect()
    # embed function for the currently playing music
    def now_playing_embed(self, song):
        title = song['title']
        link = song['link']
        thumbnail = song['thumbnail']

    # linking the variables to the embed msg
        embed = discord.Embed(title = "Счас ебашит", description= f'[{title}]({link})', colour= 0x2c76dd,)
        if thumbnail:
            embed.set_thumbnail(url=thumbnail)
        return embed
    # embed here is just a message box where it set whatever was put to the bot

    # for creating control panel on play_next
    # current issue is the PRState not working with get(bool) FIXED(used int)
    def _build_controls(self, guild_id: int) -> discord.ui.View:
        view = discord.ui.View(timeout=None)
        # Pause/Resume
        async def on_pr(interaction: discord.Interaction, ):
            try:
                vc = self.vc.get(guild_id)
                if self.IntForPR == 0:
                    self.is_playing[guild_id] = False
                    self.is_paused[guild_id] = True
                    vc.pause()
                    self.IntForPR = 1
                    await interaction.response.send_message(f"На паузе, брат {interaction.user.name}")
                else:
                    self.is_playing[guild_id] = True
                    self.is_paused[guild_id] = False
                    vc.resume()
                    self.IntForPR = 0
                    await interaction.response.send_message(f"Не на паузе, брат {interaction.user.name}")
            except Exception as e:
                print(f"[DEBUG] error on pause resume via button: {e}")
        # music Loop
        async def on_loop(interaction: discord.Interaction):
            try:
                guild_id=interaction.guild_id
                vc = self.vc.get(guild_id)
                # safe checls
                if not vc:
                    await interaction.response.send_message(f"Музыка уже закончилась, брат {interaction.user.name}")
                    return
                if guild_id not in self.musicQ or not self.musicQ[guild_id]:
                    await interaction.response.send_message("не")
                    return
                self.is_looping[guild_id] = not self.is_looping.get(guild_id, False)
                msg = "Loop started" if self.is_looping[guild_id] else "loop ended"
                await interaction.response.send_message(msg, ephemeral=True)
            except Exception as e:
                print(f"[DEBUG] Error for loop via button: {e}")
        # skip 
        async def on_skip(interaction: discord.Interaction):
            try:
                vc = self.vc.get(guild_id)
                if vc and vc.is_playing():
                    vc.stop()
                    await interaction.response.send_message("Скипнул", ephemeral=True)
                else:
                    await interaction.response.send_message("не", ephemeral=True)
            except Exception as e:
                await print(f"[DEBUG] error skip via button: {e}")
        # basicaly same as guild ensure
        async def on_kill(interaction: discord.Interaction):
            try:
                vc = self.vc.get(guild_id)
                if vc and vc.is_connected():
                    if vc.is_playing() or vc.is_paused():
                        vc.stop()
                    await vc.disconnect(force=True)
                    reply = f"Пока {interaction.user.name}"
                else:
                    reply = "че?"
                self.musicQ[guild_id] = []
                self.is_playing[guild_id] = False
                self.is_paused[guild_id] = False
                self.is_looping[guild_id] = False
                self.QInd[guild_id] = 0
                self.vc.pop(guild_id, None)
                await interaction.response.send_message(reply, ephemeral=True)
            except Exception as e:
                print(f"[DEBUG] error kill via button: {e}")
        # creating a list of buttons
        buttons = [
            ("Pause / Resume", discord.ButtonStyle.secondary, on_pr),
            ("Loop", discord.ButtonStyle.secondary, on_loop),
            ("Skip", discord.ButtonStyle.primary, on_skip),
            ("Kill", discord.ButtonStyle.danger, on_kill),
        ]
        # assignin the labels of the buttons with their styles of colourful or secondary with their pressed_events(cb)
        for label, style, cb in buttons:
            btn = discord.ui.Button(label=label, style=style)
            btn.callback = cb
            view.add_item(btn)
        return view
    # function that runs either on join or on play
    async def join_vc(self, context, channel):
        id = int(context.guild.id)
        if self.vc[id] == None or not self.vc[id].is_connected():
            self.vc[id] = await channel.connect()
    # here we check if the channel exists and if bot's connected to it, if not then await connection
            if self.vc[id] == None: # basically throwing a randomised error message
                str = random.choice(CJV)
                await context.send(str)
                return
        else:
            await self.vc[id].move_to(channel) # joinin the vc

    def extrYT(self, item):
        # for extracting data via yt_dlp
        opts = {
        "format": "bestaudio[protocol!=m3u8][protocol!=m3u8_native]/bestaudio/best",
        "noplaylist": True,
        "quiet": True,
    }
        with yt_dlp.YoutubeDL(opts) as ydl:
            # yt grab function
            try:
                if not item.startswith("http"):
                    # download can be set to true in case u want to download the videos u ask for, that also works just fine
                    info = ydl.extract_info(f"ytsearch:{item}", download = False)
                    if "entries" in info and len(info["entries"]) > 0: # I'm not sure what entries mean here honestly
                        info = info["entries"][0]
                    else:
                        return False
                else:
                    info = ydl.extract_info(item, download=False)
                return {
                    # wiring up based on the extraction
                    "link": info.get("webpage_url"),
                "thumbnail": info.get("thumbnail"),
                "source": info["url"],
                "title": info["title"],
                "headers" : info.get("http_headers", {})
                        }
            except Exception as e:
                print(f"yt_dlp failure:{e}")
                return False
            # quite self-explanatory
    async def _create_button_panel(self, UserChannel, embed, guild_id: int):
        view = self._build_controls(guild_id)
        await UserChannel.send(embed= embed, view=view)
    def play_next(self, id):
        # continuous music playing
        if not self.is_playing.get(id, False): # check the safe-boolean
            print("[DEBUG] is_playing is False, returning.")
            return

        if self.is_looping.get(id, False):
            print("Repeat is active")

        elif self.QInd[id] + 1 < len(self.musicQ[id]): # if the incremented index doesn't go further than the length(size in c++) then let it play
            print("DEBUG: Moving to next song...")
            self.QInd[id] += 1
        else:
            print("DEBUG: Queue ended, resetting states.")
            self.is_playing[id] = False
            self.is_looping[id] = False
            self.musicQ[id] = []
            self.QInd[id] = 0
            return

        song = self.musicQ[id][self.QInd[id]][0]
        embed = self.now_playing_embed(song= song)

        user_agent = song.get("headers", {}).get("User-Agent", "")
        ffmpeg_opts = {"before_options": f'-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5 -user_agent "{user_agent}"',
                "options": "-vn -ar 48000 -ac 2",}

        VoiceCh = self.vc.get(id)
        channel = self.text_channels.get(id)

        if VoiceCh and VoiceCh.is_connected():
                if channel is not None:
                    asyncio.run_coroutine_threadsafe(self._create_button_panel(channel,embed,id), self.bot.loop,)

                VoiceCh.play(
                    discord.FFmpegPCMAudio(song["source"], **ffmpeg_opts),
                    after=lambda e: (
                        print(f"FFMPEG failed: {e}") if e else None,
                        self.play_next(id)))
        else:
            print("[DEBUG]: Queue ended, resetting variables")
            self.is_playing[id] = False
            self.is_looping[id] = False
            self.musicQ[id] = []
            self.QInd[id] = 0
            self.IntForPR = 0

    # music playing function that is called on the play command
    async def play_music(self, context):
        id = int(context.guild.id)
        if self.QInd[id] < len(self.musicQ[id]):
            self.is_playing[id] = True
            self.is_paused[id] = False

# join the vc
            joinEmbed = discord.Embed(title="Нелегал пытается втиснуться...", description=(f"от {context.author}"), colour=self.embedGreen)
            joinEmbed.set_thumbnail(url=context.author.avatar)
            await context.send(embed= joinEmbed)
            await self.join_vc(context, self.musicQ[id][self.QInd[id]][1])
            await context.send("Запускаю FFmpeg...")
# setting up the embed based on the song
            song = self.musicQ[id][self.QInd[id]][0]
            embed = discord.Embed(title=song['title'], url=song['source'], colour=0x2c76dd,)
            embed.set_thumbnail(url=song['thumbnail'])
            await context.send(embed=embed)
            
# playing the song
            user_agent = song.get("headers", {}).get("User-Agent", "")
            ffmpeg_opts = {
            "before_options": f'-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5 -user_agent "{user_agent}"',
            "options": "-vn -ar 48000 -ac 2",
        }
            self.vc[id].play(
            discord.FFmpegPCMAudio(song["source"], **ffmpeg_opts),
            after=lambda e: (
                print(f"FFMPEG error: {e}") if e else None,
                self.play_next(id),
            ),
        )
            if not self.FirstPlayCalled:
                await context.send(embed = self.now_playing_embed(song=song ))
                self.FirstPlayCalled = True

            
# in case if the musicQ would be empty
        else:
            await context.send("На этом все")
            self.QInd[id] = 0
            self.is_playing[id] = False

    @commands.Cog.listener()
    async def on_command_error(self, context, error):
        print(f"COMMAND ERROR: {error}")

    
    # all of the text commands have their help tied but to put it blantly:
    # play function looks for the music u typed for and then connects to the vc and calls the play_music
    @commands.command(name="play", aliases=["p"], help="Запускает то что ты вставил(Что ссылка что запрос по скорости обработки не сильно отличаются)")
    async def play(self, context, *arg):
        search = " ".join(arg)
        id = int(context.guild.id)
        try:
            userChannel = context.author.voice.channel
            self.text_channels[id] = context.channel
        except:
            await context.send("В войс зайди тогда и поговорим")
            return
        if not arg:
            if len(self.musicQ[id]) == 0:
                await context.send("Тут нихуя нет брат")
                return
            elif not self.is_playing[id]:
                if self.musicQ[id] == None or self.vc[id] == None:
                    await self.play_music(context)
                else:
                    self.is_paused[id] = False
                    self.is_playing[id] = True
                    self.vc[id].resume()
            else:
                return
        else:
            song = self.extrYT(search)
            if not song:
                await context.send("Не могу брат")
            else:
                print("Found the song, starting up")
                self.musicQ[id].append([song,userChannel])
                embed = discord.Embed(title=song['title'], colour= 0x2c76dd, description= "новый трек!")
                await context.send(embed=embed)
                if not self.is_playing[id]:
                    await self.play_music(context)
                else:
                    Prefinal_msg = ["**Текущая очередь:**\n"]
                    for x, currS in enumerate(self.musicQ[id]):
                        item = currS[0]
                        currTitle = item.get('title', 'Unknown title')
                    
                        currIndex = self.QInd.get(id,0)
                        prefix = "> " if x == currIndex else f"{x + 1}. "
                        Prefinal_msg.append(f"{prefix}**{currTitle}**")
                    final_msg = "\n".join(Prefinal_msg)
                    await context.send(final_msg)
    
    @commands.command(
            name="pause",
            aliases=["stop", "стоп", "пауза"],
            help="Ставит текущий трек на паузу")
    # Pauses the music
    async def pause_music(self, context):
         id = int(context.guild.id)
         if id not in self.vc or not self.vc[id]:
            await context.send(f"Нечего ставить на паузу {self.author}")
            return
         if self.is_playing.get(id, False):
             await context.send("На паузе брат")
             self.is_playing[id] = False
             self.is_paused[id] = True
             self.vc[id].pause()
         else:
             await context.send("Нихера не играет")
    # returns a list of current state of musicQ
    @commands.command(name = "list", aliases=["очередь", "список", "queue"], help="Показывает текущую очередь треков")
    async def list_music(self,context):
        id = int(context.guild.id)
        if self.musicQ[id] == []:
            await context.send("Список музыки пуст, нечего тут делать")
        else:
            Prefinal_msg = ["**Текущая очередь:**\n"]
            for x, currS in enumerate(self.musicQ[id]):
                item = currS[0]
                currTitle = item.get('title', 'Unknown title')

                currIndex = self.QInd.get(id,0)
                prefix = "> " if x == currIndex else f"{x + 1}. "
                Prefinal_msg.append(f"{prefix}**{currTitle}**")
            final_msg = "\n".join(Prefinal_msg)
            await context.send(final_msg)
    @commands.command(
                name="resume",
                aliases=["r", "возобновить", "продолжить"],
                help="Возобновляет музыку")
    # resumes the music
    async def resume_music(self,context):
        id = int(context.guild.id)
        if not self.vc[id]:
                await context.send(f"Нечего восстанавливать {self.author}")
        elif self.is_paused.get(id, False):
                 await context.send("Возобновили")
                 self.is_playing[id] = True
                 self.is_paused[id] = False
                 self.vc[id].resume()
    @commands.command(name="clear", aliases=["clr"], help="Очищает всю очередь музыки")
    # clears the queue and index
    async def clear_music(self, context):
        id = int(context.guild.id)
        if not self.vc.get(id):
            await context.send(f"Не")
            return
        self.musicQ[id] = []
        self.QInd[id] = 0
        self.is_looping[id] = self.is_playing[id] = False

        vc = self.vc.get(id)
        if vc and vc.is_playing():
            vc.stop()
        await context.send(f"gotovo {context.author.name}")
    @commands.command(
            name="repeat",
            aliases=["rep", "повтор", "репит", "повторить"],
            help="Данная музыка будет проигрываться бесконечно, выключить можно той же функцией")
    # puts the track on the loop
    async def repeat_music(self,context):
        id = int(context.guild.id)
        if not self.vc.get(id):
            await context.send(f"Поздно брат {context.author.name}")
            return
        if not self.musicQ.get(id):
            await context.send("Очередь пуста")
            return
        self.is_looping[id] = not self.is_looping.get(id, False)

        if self.is_looping[id]:
            await context.send("Loop started")
        else:
            await context.send("loop ended")

    

    @commands.command(name="join", aliases=["j"], help="Нелегал зайдет в канал")
    # getting bot on vc
    async def join(self, context):
        if not context.guild:
            await context.send("Join error")
            return
            
        id = context.guild.id
        self._ensure_guild_initialized(id) # safe check for joinin
        
        if context.author.voice and context.author.voice.channel:
            userChannel = context.author.voice.channel
            await self.join_vc(context, userChannel)
            await context.send(f'Connected to {userChannel}')
        else:
            await context.send("В канал зайди тогда и поговорим")    
    @commands.command(
            name="leave",
            aliases=["l"],
            help="Нелегал покинет канал")
    async def leave(self,context):
        # leave the vc
        id = int(context.guild.id)
        vc = self.vc.get(id)
        if vc and vc.is_connected():
            if vc.is_playing() or vc.is_paused():
                vc.stop()
            await context.send(f'Пока {context.author.name}')
            await self.vc[id].disconnect(force=True)
            self.musicQ[id] = []    
            self.is_playing[id] = self.is_paused[id] = self.is_looping[id] = False
            self.QInd[id] = 0
            self.vc.pop(id,None)
        else:
            self.musicQ[id] = []    
            self.is_playing[id] = self.is_paused[id] = self.is_looping[id] = False
            self.QInd[id] = 0
            self.vc.pop(id,None)
            await context.send("че?")
    @commands.command(name = "remove", aliases=["удалить"], help="удаляет песню из очереди(если удалить ту которая уже проигрывается оно продолжит играть)")
    # removes the song from the q
    async def remove_song(self, context):
        id = int(context.guild.id)
        if self.vc.get(id) and self.musicQ.get(id):
            Prefinal_msg = ["Что удаляем?\n"]
            currIndex = self.QInd.get(id, 0)
            for x, currS in enumerate(self.musicQ[id]):
                item = currS[0]
                currTitle = item.get('title', 'Unknown title')
                prefix = "> " if x == currIndex else f"{x + 1}. "
                Prefinal_msg.append(f"{prefix}**{currTitle}**")
            Prefinal_msg = "\n".join(Prefinal_msg)
            await context.send(Prefinal_msg)
            RemoveEmbed = discord.Embed(title=(f"\n от 1 до {len(self.musicQ[id])}"))
            await context.send(embed=RemoveEmbed)
            # checks the next msg for the number
            def check(m):
                return m.author == context.author and m.channel == context.channel
            try:
                reply = await self.bot.wait_for("message", check=check, timeout = 30.0)
                match = re.search(r'\d+', reply.content)
                if not match:
                    await context.send("Тут нет чисел брат")
                    return
                awaited_index = int(match.group()) - 1
                if 0 <= awaited_index < len(self.musicQ[id]):
                    removedSong = self.musicQ[id].pop(awaited_index)
                    if awaited_index < self.QInd.get(id,0):
                        self.QInd[id] -= 1
                    removedTitle = removedSong[0].get('title', 'unknown title')
                    await context.send(f"Удалил трек **{removedTitle}**")
                else:
                    await context.send("Такого не существует!")
            except asyncio.TimeoutError:
                await context.send("Время вышло, у тебя было 30 секунд на выбор")
        else:
            await context.send("Ты должен быть в войсе и список музыки не должен быть пустым")

    @commands.command(name="skip", aliases=["скип"], help="Пропускает текущий трек")
    # skips the current track
    async def skip(self, context):
        id = int(context.guild.id)
        vc = self.vc.get(id)
        if vc and vc.is_playing():
            vc.stop()
            await context.send("💀 Skipped")
        else:
            await context.send("Дальше нихера нет брат")


# sets the cog
async def setup(bot):
    try:
        print("Loadin music command list")
        await bot.add_cog(ComBot(bot))
        print("Loaded music command list")
    except Exception as e:
        print(f"error with command_bot for music {e}")
        raise e