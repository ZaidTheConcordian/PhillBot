import discord
from discord import app_commands
from discord.ext import commands
from philerfunctions import *


def getLeaderboard():
    with open ("userdata.json", 'r') as f:
        data = json.load(f)
            
    sortedList = sorted(data, key= lambda x: x["inventory"]["racepoints"], reverse=True)
    
    leaderboard = {}

    counter = 0
    for user in sortedList:
        if counter == 20:
            break
        name = user["discordname"]
        snowflakes = user["inventory"]["racepoints"]
        leaderboard[name] = snowflakes
        counter += 1


    return leaderboard

class raceleaderboard(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_ready(self):
        print("Loaded inventory command")
    

    @commands.command()
    async def raceleaderboard(self, ctx):
        print(getLeaderboard())
        leaderboard = getLeaderboard()

        embed = discord.Embed(title="Snowflake Leaderboard", color=discord.Color.blue())
        counter = 1
        for user, score in leaderboard.items():
            embed.add_field(name=f"{counter}. {user}", value=f"{score} ❄️", inline=True)
            #if counter == 10:
                #await ctx.reply(embed=embed)
                #embed = discord.Embed(title="Snowflake Leaderboard P2", color=discord.Color.blue())
            counter += 1
        await ctx.reply(embed=embed)

    @app_commands.command(name="raceleaderboard", description="Displays the top 20 snowflake collectors")
    async def slashRaceleaderboard(self, interaction = discord.Interaction):
        leaderboard = getLeaderboard()

        embed = discord.Embed(title="Snowflake Leaderboard", color=discord.Color.blue())
        counter = 1
        for user, score in leaderboard.items():
            embed.add_field(name=f"{counter}. {user}", value=f"{score} ❄️", inline=True)
            #if counter == 10:
                #await ctx.reply(embed=embed)
                #embed = discord.Embed(title="Snowflake Leaderboard P2", color=discord.Color.blue())
            counter += 1
        await interaction.response.send_message(embed=embed)

    @commands.command()
    async def getracewinners(self, ctx):
        with open ("userdata.json", 'r') as f:
            data = json.load(f)
                
        sortedList = sorted(data, key= lambda x: x["inventory"]["racepoints"], reverse=True)
        place = 20
        offset = -19
        for profile in sortedList:
            userid = profile["userid"]
            user = self.bot.get_user(userid)
            print(user)
            snowflakes = profile["inventory"]["racepoints"]
            crystals = 0

            if place > 19:
                crystals = 10000
            elif place > 18:
                crystals = 7500
            elif place > 17:
                crystals = 6000
            elif place > 14:
                crystals = 5000
            elif place > 11:
                crystals = 3000
            elif place > 6:
                crystals = 2000
            else:
                crystals = 1000


            try:
                await ctx.send(f'**{place + offset}**. {user.mention} (ID **{profile["playerID"]}**) won **{crystals}** crystals by collecting **{snowflakes}** snowflakes. ❄️')

                place -= 1
                offset += 2
            except:
                print("User left sever. Excluded")

            if place <= 0:
                break

async def setup(bot):
    await bot.add_cog(raceleaderboard(bot))