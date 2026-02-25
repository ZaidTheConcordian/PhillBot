import discord
from discord.ext import commands
from philerfunctions import *

class jackpotResults(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_ready(self):
        print("Loaded inventory command")
    

    @commands.command()
    async def jackpotresults(self, ctx):

        canUseCommand = checkRole(ctx.author, "Clown")

        if not canUseCommand:
            await ctx.reply("You can't use that command.")
            return
        
        winners = [25000, 10000, 10000, 7500, 7500, 7500]
        with open("jackpotPool.json", "r") as f:
            data = json.load(f)

        x = 0
        for x in range(len(winners)):
            winner = choice(data)
            data = list(filter(lambda a: a != winner, data))
            print(data)

            winner = self.bot.get_user(winner)

            profile = getUserValues(winner.id)

            await ctx.send(f'🌟 {winner.mention} (ID **{profile["playerID"]}**) has won **{winners[x]}** crystals 🌟')
            x += 1

async def setup(bot):
    await bot.add_cog(jackpotResults(bot))