import json
import time
from discord.ext import commands
from philerfunctions import *
import datetime
import bs4
import requests

def checkProfileID(playerid):

    source = requests.get(f"https://paladins-tracker.de/player/{playerid}").text

    soup = bs4.BeautifulSoup(source, features="html.parser")

    notFound = soup.find_all('div', class_="alert alert-danger mt-3")

    contextList = []
    for item in notFound:
        contextList.append(item.text)

    if len(contextList) > 1:
        return False

    playerContent = soup.find('div', class_="player-meta clearfix")

    playerName = playerContent.find('span', class_="player-username")

    username = playerName.text

    return username


class idCommand(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_ready(self):
        print("Loaded id command")
    

    @commands.command()
    async def id(self, ctx, *, playerid):

        age = checkAccountAge(ctx)
        print(age)



        if age < 14:
            await ctx.reply("Your discord account has to be atleast 2 weeks old before you can create a profile.")
            return

        numbers = "1 2 3 4 5 6 7 8 9 0".split(" ")

        for number in playerid:
            if str(number) not in numbers:
                await ctx.reply("Invalid ID.")
                return

        authorid = ctx.author.id

        profile = getUserValues(authorid)

        try:
            if profile["banker"]:
                await ctx.reply("Your ID is locked.")
                return
        except:
            print("New profile")

        existingProfile = readData("playerID", playerid)

        if existingProfile != None:
            username = existingProfile["discordname"]
            await ctx.reply(f"This ID is already owned by **{username}**")

        elif profile != None:
            replaceUserValue(authorid, "playerID", playerid)
            await ctx.reply("Your ID has been updated.")

        else:
            playerdic = {"userid": authorid,
                                "discordname": ctx.author.name,
                                "playerID": playerid,
                                "totalEarnings": 0,
                                "crystals": 0,
                                "gambleEarnings": 0,
                                "totalGambled": 0,
                                "banker": False,
                                "level": 0,
                                "equippedBanner": "default",
                                "banners": ["default"],
                                "lastMatch": "2022/10/30",
                                "inventory": {
                                    "freespins": 0,
                                    "lootboxes": 0,
                                    "rouletteGames": 0,
                                    "rewards": 0,
                                    "guessGames": 0
                                }
                                }
            
            appendToData(playerdic)
            await ctx.reply("Profile successfully created.")

        print("Inspecting id...")

        """"
        validID = checkProfileID(str(playerid))
        print(validID)
        if validID == False:
            channel = self.bot.get_channel(1056896977532624947)
            embed = discord.Embed(title=f"Suspicious Account detected {ctx.author}", description=f"Account doesn't exist or is private\n{ctx.author.mention}", color=discord.Color.red())
            await channel.send(embed=embed)
        """
        
async def setup(bot):
    await bot.add_cog(idCommand(bot))