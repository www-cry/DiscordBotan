# Discord BotAn

A multi-cog discord bot build with discord.py including such functions as:

## Music player

![🎶🎵](src/ForReadMeSShots/MusicPart.png)

## Automod

![👮‍♂️](src/ForReadMeSShots/AutomodExample.png)

## OpGg checking for league of legends

![🅾🅿](src/ForReadMeSShots/OPGGCheck.png)

## To create your own bot:

1) Go to the https://discord.com/developers/home

![](src/ForReadMeSShots/DiscordDev.png)

2) Authorise there

3) Go to applications

4) Create an app

![](src/ForReadMeSShots/AppCreation.png)

5) In "The bot" section put the checks for privileges

6) in the rights for the bot set up the administrator and reset the token, save it for later

![](src/ForReadMeSShots/Rights.png)

7) In the installation section get the link and enter it in the browser

8) after you go to the discord and select on which server does the bot go

Fact_Check: >[After installing the bot with it's role shift the bot's role above everyone else to prevent someone from getting the unwanted rights]

# Now to installing

9) Download a compiler with python 3.14(the 3.14 is needed because PyNaCl wasn't working properly with the newer versions)

10) Download the following: FFMPEG(required for music playing), Deno(required for searching the videos from youtube)

11) clone the repo from github:

```bash
git clone <https://github.com/www-cry/DiscordBotan>
cd <DiscordBotan>
```

12) In the terminal create a virtual environment:
```
for Windows Powershell:
py -3.14 -m venv .venv
.venv\Scripts\Activate.ps1
```

```
for CMD:
py -3.14 -m venv .venv
.venv\Scripts\activate.bat
```

```
for Linux | macOS:
py -3.14 -m venv .venv
source .venv/bin/activate
```

13) Once completed install additional dependencies through the:

```
pip install -r requirements.txt
```
A little thing to mention: if yt-dlp fails retry to download it via yt-dlp[default]

14) rename .env.example to .env and assign discordToken to ur token from step 9

15) run the main.py


# Installing the FFMPEG / Deno (MANDATORY FOR BOT WORKING)

Windows installer:
irm https://deno.land/install.ps1 | iex
MacOS & Linux:
curl -fsSL https://deno.land/install.sh | sh

https://www.gyan.dev/ffmpeg/builds/ffmpeg-git-full.7z

once installed push them both to the environmental variables in PATH

 ![Open the editor](src/ForReadMeSShots/EnvVar1.png)

 ![Get to path](src/ForReadMeSShots/EnvVar2.png)

 ![And add them](src/ForReadMeSShots/EnvVar3.png)


 # General list of what was used:

 - [opgg.py](https://pypi.org/project/opgg.py/)
 - [discord.py](https://pypi.org/project/discord.py/)
 - [ffmpeg](https://www.gyan.dev/ffmpeg/builds/ffmpeg-git-full.7z)
 - [deno](https://deno.com/)
 - [davey](https://pypi.org/project/davey/)
 - [yt-dlp](https://pypi.org/project/yt-dlp/)
 - [urllib3](https://pypi.org/project/urllib3/)
 - [PyNaCl](https://pypi.org/project/PyNaCl/)