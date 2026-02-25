import discord
from discord import app_commands
from discord.ext import commands
from philerfunctions import *
from random import randint

def tossAcoin(chance):
    return randint(1, 100) <= chance

class coinflip(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.command()
    async def coinflip(self, ctx):

        try:
            amount = int(ctx.message.content.split(' ') [2])

        except:
            await ctx.reply("Invalid crystal number.")
            return

        authorid = ctx.author.id

        profile = getUserValues(authorid)

        if profile is None:
            await ctx.reply("You dont have a profile.")
            return
        
        crystals = profile["crystals"]

        if crystals >= 5000:
            await ctx.reply("You have reached the limit of 5k crystals. Leave some for the rest greedy muffin.")
            return


        if int(amount) > crystals:
            await ctx.reply("You dont have enough crystals.")
            return
        
        if int(amount) < 400:
            await ctx.reply("You need to bet atleast **400** crystals.")
            return

        if amount % 200 != 0:
            await ctx.reply("Your number has to be dividable by 200")
            return


        if crystals + amount > 5000:
            maxBet = 5000 - crystals
            await ctx.reply(f"You cant bet more than **{maxBet}** crystals because you would surpass the limit of 5k.")
            return

        addGambleSpendings(authorid, int(amount))

        chance = 45
        if crystals >= 3000:
            chance = 35

        if tossAcoin(chance):
            addCrystals(authorid, int(amount))
            addGambleEarnings(authorid, int(amount))
            await ctx.reply(f"Congrats you won! Your total crystal amount is now **{crystals + int(amount)}**")
        else:
            subtractCrystals(authorid, int(amount))
            await ctx.reply(f"You lost. Nobody beats Philer. Your total crystal amount is now **{crystals - int(amount)}**")

async def setup(bot):
    await bot.add_cog(coinflip(bot))