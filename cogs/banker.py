import discord
from discord.ext import commands
from discord import app_commands
from philerfunctions import *

class banker(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_ready(self):
        print("Loaded inventory command")
    

    @commands.command()
    async def banker(self, ctx, *, account):
        profile = getUserValues(pingToID(account))

        if not checkRole(ctx.author, "Clown"):
            await ctx.reply("You can't use that command")
            return
        
        dcID = profile["userid"]
        isBanking = profile["banker"]
        if not isBanking:
            replaceUserValue(dcID, "banker", True)
            await ctx.reply(f'**{profile["discordname"]}** is now marked as banker.')
        else:
            replaceUserValue(dcID, "banker", False)
            await ctx.reply(f'**{profile["discordname"]}** is no longer marked as banker.')

    @commands.command()
    async def getbankers(self, ctx):

        if not checkRole(ctx.author, "Clown"):
            await ctx.reply("You can't use that command")
            return
        
        with open("userdata.json", "r") as fa:
            data = json.load(fa)
        
        for profile in data:
            if profile["banker"]:
                await ctx.send(f'**{profile["discordname"]}** (ID **{profile["playerID"]}**) is currently marked as banker.')


async def setup(bot):
    await bot.add_cog(banker(bot))
