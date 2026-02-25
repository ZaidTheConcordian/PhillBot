import discord
from discord.ext import commands
from philerfunctions import *
import asyncio
from random import randint, random








class match(commands.Cog):
    def __init__(self, bot):
        self.bot = bot





    @commands.Cog.listener()
    async def on_ready(self):
        print("Loaded inventory command")
    

    #@commands.cooldown(1, 300, commands.BucketType.user)
    @commands.command()
    async def match(self, ctx):

        guild = ctx.guild

        if ctx.author.voice is None:
            await ctx.reply("You are not in a vc.")
            return
        
        vc = ctx.author.voice.channel


        if len(vc.members) > 5:
            await ctx.reply("There are too many people in your vc.")
            return
        
        elif len(vc.members) < 5:
            await ctx.reply("There are too less people in your vc.")
            return


        winners = ''
        for user in vc.members:
            profile = getUserValues(user.id)
            winners += f"{user.name}, "

            lootboxRange = 5

            if user in guild.premium_subscribers:
                lootboxRange = 3

            if profile is not None:
                addCrystals(user.id, 400)
                addProfileValue(user.id, "level", 1)
                updatePugActivity(user.id)

                if randint(1,lootboxRange) == 2:
                    await ctx.send(f"{user.mention} just received a Lootbox!")
                    addInventoryItem(user.id, "lootboxes", 1)
                    
                profile = getUserValues(user.id)
                if profile["level"] % 5 == 0 and profile["level"] > 5:
                    await ctx.send(f'{user.mention} just reached level **{profile["level"]}** and got a reward.')
                    addInventoryItem(user.id, "rewards", 1)

            else:
                await ctx.send(f"{user.mention} you dont hsave a profile yet. Check your dm's to claim your prize.")
                dms = await user.create_dm()
                code = generateCode(400)
                await dms.send(f'1. Create a profile by using `phil id "yourplayerid"` \n2. Redeem the following code by using !phil redeem `code`\n{code}')

        await ctx.reply(f"**{winners}** just won **400** crystals!")


    @commands.command()
    async def reward(self, ctx):
        profile = getUserValues(ctx.author.id)



        if profile == None:
            await ctx.reply("You dont have a profile yet.")
            return
        
        rewards = profile["inventory"]["rewards"]
        banners = profile["banners"]
        level = profile["level"]

        if rewards <= 0:
            await ctx.reply("You dont have any rewards to claim.")
            return
        
        if "harambe" not in banners and level >= 20:
            addBanner(ctx.author.id, "harambe")
            await ctx.reply("You received the **Crazy Harambe Quote** banner.")
        
        elif "greatestplayer" not in banners and level >= 20:
            addBanner(ctx.author.id, "greatestplayer")
            await ctx.reply("You received the **Greatest Player** banner.")

        elif "legolas" not in banners and level >= 30:
            addBanner(ctx.author.id, "legolas")
            await ctx.reply("You received the **LegolasTurbosex Decline** banner.")

        else:
            rndm = random()
            #print(rndm)
            if rndm > 0.9: # 90 - 100 10%
                lootboxAmount = randint(1, 3)
                addInventoryItem(ctx.author.id, "lootboxes", lootboxAmount)
                await ctx.reply(f"You received **{lootboxAmount}** Lootboxes 💼.")

            elif rndm > 0.75: # 75 - 90 15%
                amount = randint(1, 2)
                addInventoryItem(ctx.author.id, "guessGames", amount)
                await ctx.reply(f"You wont **{amount}** Guess Game tickets 🎲.")

            elif rndm > 0.55: # 55 - 75 20%
                amount = choice((200, 400))
                addCrystals(ctx.author.id, amount)
                await ctx.reply(f"You received **{amount}** crystals 💎.")
            else:
                amount = randint(2, 4)
                addInventoryItem(ctx.author.id, "freespins", amount)
                await ctx.reply(f"You received **{amount}** free spins 🎰.")

        removeInventoryItem(ctx.author.id, "rewards", 1)
async def setup(bot):
    await bot.add_cog(match(bot))