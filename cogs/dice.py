from discord.ext import commands
from philerfunctions import *
import asyncio

class dice(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_ready(self):
        print("Loaded id command")
    

    @commands.command()
    async def dice(self, ctx):
        try:
            opponent = self.bot.get_user(pingToID(ctx.message.content.split(' ') [2]))
            amount = int(ctx.message.content.split(' ') [3])
        except:
            await ctx.reply("Something went wrong. Try again.")
            return
        
        ownProfile = getUserValues(ctx.author.id)

        level = ownProfile["level"]
        crystals = ownProfile["crystals"]


        limit = calculateLevelCrystalRel(level)

        if crystals > limit and amount != 0:
            await ctx.reply("You currently own more crystals than your limit. Use 0 crystals to play games.")
            return


        cangamble = ableToGamble(ctx.author.id, int(amount))

        if cangamble != True:
            await ctx.reply(cangamble)
            return
        
        if amount % 200 != 0:
            await ctx.reply("Your number has to be dividable by 200.")
            return
        

        if amount < 0:
            await ctx.reply("Your number can't be negative.")
            return

        opponentProfile = getUserValues(opponent.id)

        if opponentProfile is None:
            await ctx.reply("Opponent doesn't have a profile.")
            return
        
        if opponentProfile["crystals"] < amount:
            await ctx.reply("Opponent doesn't have enough crystals.")
            return
        
        yes = '✔️'
        no = '❌'

        validReactions = ['❌',  '✔️']

        message = await ctx.reply(f"Challenged **{opponent.name}** to a Dice game. Waiting for him/her to accept the match.")

        await message.add_reaction(yes)
        await message.add_reaction(no)

        
        try:
            def check(reaction, user):
                return user == opponent and str(reaction.emoji) in validReactions

            reaction, user = await self.bot.wait_for('reaction_add', timeout=60.0, check=check)

        except asyncio.TimeoutError:
            await ctx.send("Offer expired.")
            return

        if str(reaction.emoji) == no:
          await ctx.send(f"{ctx.author.mention} {opponent.name} did not accept your match.")
          return


        if opponentProfile["crystals"] < amount:
            ctx.send("Opponent doesnt have enough crystals anymore.")
            return
        

        if cangamble != True:
            await ctx.reply(cangamble)
            return

      

        if str(reaction.emoji) == yes:
            await ctx.send(f"{ctx.author.mention} {opponent.mention}")
            dice = randrange(1, 7)
            dice2 = randrange(1, 7)




            winnertitle = ''
            if dice != dice2:
                if dice > dice2:
                    winnertitle = f"{ctx.author.name} won"
                    addCrystals(ctx.author.id, int(amount))
                    subtractCrystals(opponent.id, int(amount))
                else:
                    winnertitle = f"{opponent.name} won"
                    addCrystals(opponent.id, int(amount))
                    subtractCrystals(ctx.author.id, int(amount))
            else:
                winnertitle = "Draw"
            
            embed = discord.Embed(title=winnertitle, color=discord.Color.green())
            embed.add_field(name=f"{ctx.author.name}'s score", value=f"🎲 {dice}", inline=False)
            embed.add_field(name=f"{opponent.name}'s score", value=f"🎲 {dice2}", inline=False)
            await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(dice(bot))
