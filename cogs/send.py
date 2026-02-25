import discord
from discord.ext import commands
from philerfunctions import *


checkSendings = {}

async def checkUserSendings(user, amount, bot, msg):
    print(user.name)
    if user.name not in checkSendings:
        checkSendings[user.name] = 0
    
    checkSendings[user.name] += amount
    if checkSendings[user.name] % 5000 == 0:
        channel = bot.get_channel(1056896977532624947)
        crystals = checkSendings[user.name]
        embed = discord.Embed(color=discord.Colour.red(), title="Suspicious crystal sending activity detected", description=f"{user.mention} sent more than {crystals} crystals since launch.\n\nLast send message: {msg}")
        embed.set_footer(text="User might have to be inspected.")

        await channel.send(embed=embed)
        




class sendCommand(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_ready(self):
        print("Loaded inventory command")
    

    @commands.command()
    async def send(self, ctx):
        try:
            amount = int(ctx.message.content.split(' ') [3])
            requestedProfile = pingToID(ctx.message.content.split(' ') [2])
        except:
            await ctx.reply("Invalid profile or crystal amount.")
            return
        
        requestedProfile = getUserValues(requestedProfile)
        ownProfile = getUserValues(ctx.author.id)

        banker = ownProfile["banker"]

        if banker:
            await ctx.reply("You can't use that command.")
            return

        crystals = ownProfile["crystals"]
        level = ownProfile["level"]
        limit = calculateLevelCrystalRel(level)

        print(limit)

        if crystals > limit:
            await ctx.reply("You currently own more crystals than your limit means you cant send crystals.")
            return

        amount = int(amount)

        if crystals > 5000 or amount < 0:
            await ctx.reply("Nice try you muffin.")
            return


        if requestedProfile is None:
            await ctx.reply("Profile not found.")
            return
        
        if ownProfile is None:
            await ctx.reply("You don't have a profile.")
            return


        if amount > crystals:
            await ctx.reply("You don't have enough crystals.")
            return

        if amount % 200 != 0:
            await ctx.reply("Your amount has to be dividable by 200.")
            return
        

        addCrystals(requestedProfile["userid"], amount)
        subtractCrystals(ctx.author.id, amount)
        await ctx.reply(f'Sucessfully added **{amount}** crystals to **{requestedProfile["discordname"]}**')
        await checkUserSendings(ctx.author, int(amount), self.bot, ctx.message.content)

        print(ctx.message.channel.name)
        channelNameList = ['hangman', 'philjack', 'party', 'connect']
        if any(map(ctx.message.channel.name.__contains__, channelNameList)):
            print("Temporary Channel found")
            embed = discord.Embed(color=discord.Colour.red(), title="User used send command in temporary channel", description=f"{ctx.author.mention} used the command.\n\nMessage: {ctx.message.content}")
            embed.set_footer(text="User might be secretly bankinig")
            channel = self.bot.get_channel(1056896977532624947)
            await channel.send(embed=embed)

async def setup(bot):
    await bot.add_cog(sendCommand(bot))