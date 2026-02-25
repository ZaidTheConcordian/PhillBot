import discord
from discord.ext import commands
from philerfunctions import *

class coderedeem(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_ready(self):
        print("Loaded inventory command")
    

    @commands.command()
    async def redeem(self, ctx):
        try:
            code = ctx.message.content.split(' ') [2]
            print(code)
        except:
            await ctx.reply("You have to enter a code.")
            return
        
        with open("redeems.json", "r") as f:
            data = json.load(f)
        
        foundCode = False
        value = 0
        for item in data:
            if item["code"] == code:
                value = item["value"]
                foundCode = True
                data.remove(item)
                break
        
        if foundCode:
            with open("redeems.json", "w") as fa:
                json.dump(data, fa, indent=3)
            addCrystals(ctx.author.id, int(value))
            await ctx.reply(f"Successfully added **{value}** crystals to your account")
            return
        else:
            await ctx.reply("Invalid code.")

async def setup(bot):
    await bot.add_cog(coderedeem(bot))