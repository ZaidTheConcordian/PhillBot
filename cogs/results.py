import discord
from discord import app_commands
from discord.ext import commands
from philerfunctions import *

class reset(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="clear", description="Resets every winner.")
    async def clearresults(self, interaction: discord.Interaction):
        user = interaction.user
        
        canUseCommand = checkRole(user, "Clown")

        if not canUseCommand:
            await interaction.response.send_message("You can't use that command.")
            return
        
        with open("userdata.json", "r") as f:
            data = json.load(f)
        
        for profile in data:
            if profile["crystals"] >= 400:
                profile["crystals"] = 0
        
        with open("userdata.json", "w") as fa:
            json.dump(data, fa, indent=5)
        
        await interaction.response.send_message("Reset every winner.")

    @commands.command()
    async def results(self, ctx):
        user = ctx.author
        
        guild = ctx.guild

        canUseCommand = checkRole(user, "Clown")

        if not canUseCommand:
            await ctx.reply("You can't use that command.")
            return

        with open("userdata.json", "r") as f:
            data = json.load(f)


        total = 0
        for profile in data:
            crystals = profile["crystals"]
            banker = profile["banker"]
            level = profile["level"]

            activity = checkRecentPugActivity(profile["userid"])

            limit = calculateLevelCrystalRel(level)

            dayLimit = 14
            user = self.bot.get_user(profile["userid"])

            if user in guild.premium_subscribers:
                dayLimit = 21

            if crystals > limit:
                crystals = limit

            if crystals >= 400 and banker == False and activity <= dayLimit:
                await ctx.send(f'**{profile["discordname"]}** (ID **{profile["playerID"]}**) has won **{crystals}** crystals.')
                addTotalEarnings(profile["userid"], int(crystals))
                if profile["level"] - 2 <= 0:
                    replaceUserValue(profile["userid"], "level", 0)
                else:
                    removeLevel(profile["userid"], 2)
                total += crystals
            
        
        await ctx.send(f"Crystals in total: **{total}**")

    @commands.command()
    async def setlevel(self, ctx):

        if not checkRole(ctx.author, "Clown"):
            await ctx.reply("You can't use that command.")
            return

        try:
            account = ctx.message.content.split(' ') [2]
            level = int(ctx.message.content.split(' ') [3])
        
            account = pingToID(account)
            account = self.bot.get_user(account)

        except:
            await ctx.reply("Something went wrong.")
            return


        replaceUserValue(account.id, "level", int(level))
        await ctx.reply(f"Sucessfully changed **{account.name}'s** level")


async def setup(bot):
    await bot.add_cog(reset(bot))