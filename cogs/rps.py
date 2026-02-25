import discord
from discord.ext import commands
from discord import Button
from philerfunctions import *
import asyncio


class rps(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_ready(self):
        print("Loaded rps command")
    

    @commands.command()
    #@levelCheck(5)
    async def rps(self, ctx):

        try:
            opponent = self.bot.get_user(pingToID(ctx.message.content.split(' ') [2]))
            amount = int(ctx.message.content.split(' ') [3])
        except:
            await ctx.reply("Something went wrong. Try again")
            return
        

        ownProfile = getUserValues(ctx.author.id)

        level = ownProfile["level"]
        crystals = ownProfile["crystals"]


        limit = calculateLevelCrystalRel(level)

        if crystals > limit and amount != 0:
            await ctx.reply("You currently own more crystals than your limit. Use 0 crystals to play games.")
            return


        cangamble = ableToGamble(ctx.author.id, amount)

        if cangamble != True:
            await ctx.reply(cangamble)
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
        
        if int(amount) % 200 != 0:
            await ctx.reply("You number has to be dividable by 200.")
            return
        
        if opponentProfile["crystals"] + amount > 5000:
            await ctx.reply(f'Opponent has too many crystals. The maximum challange amount is **{5000 - opponentProfile["crystals"]}.**')
            return

        setattr(discord.Member, "rpsChoice", None)

        yes = '✔️'
        no = '❌'

        validReactions = ['❌',  '✔️']

        message = await ctx.reply(f"Challenged **{opponent.name}** to a Rock Paper Scissors. Waiting for him/her to accept the match.")


        await message.add_reaction(yes)
        await message.add_reaction(no)

        
        try:
            def check(reaction, user):
                return user == opponent and str(reaction.emoji) in validReactions

            reaction, user = await self.bot.wait_for('reaction_add', timeout=60.0, check=check)

        except asyncio.TimeoutError:
            await ctx.send("Offer expired.")
            return
        
        
        if str(reaction.emoji) == yes:
            cangamble = ableToGamble(ctx.author.id, amount)

            if cangamble != True:
                await ctx.reply(f"{ctx.author.mention} doesn't have enough crystals anymore.")
                return


            playerList = [ctx.author, opponent]

            subtractCrystals(ctx.author.id, int(amount))
            subtractCrystals(opponent.id, int(amount))

            def embedCreator(choice1, choice2):
                embed = discord.Embed(title=f"{ctx.author.name} vs {opponent.name}", color=discord.Color.dark_teal())
                embed.add_field(name=f"{ctx.author.name}'s choice", value=choice1)
                embed.add_field(name=f"{opponent.name}'s choice", value=choice2, inline=False)

                return embed

            def check2(xd: discord.Interaction):
                return xd.user in playerList

            rockButton = discord.ui.Button(style=discord.ButtonStyle.gray, custom_id="1", label="Rock")
            paperButton = discord.ui.Button(style=discord.ButtonStyle.green, custom_id="2", label="Paper")
            scissorsButton = discord.ui.Button(style=discord.ButtonStyle.blurple, custom_id="3", label="Scissors")




            viewUI = discord.ui.View()
            viewUI.add_item(rockButton)
            viewUI.add_item(paperButton)
            viewUI.add_item(scissorsButton)

            startEmbed = embedCreator("No selection made yet", "No selection made yet")
            msg = await ctx.send(embed=startEmbed, view=viewUI)


            global p1Choice
            global p2Choice


            p1Choice = None
            p2Choice = None


            global p1ChoiceText
            global p2ChoiceText


            p1ChoiceText = None
            p2ChoiceText = None

            global p1Message
            global p2Message
            p1Message = "No selection made yet"
            p2Message = "No selection made yet"


            async def rockbuttonCallback(interaction):
                if interaction.user not in playerList:
                    await interaction.response.send_message(content="You can't interact with the buttons.", ephemeral=True)
                    return

                global p1Message
                global p2Message

                global p1Choice
                global p2Choice

                
                global p1ChoiceText
                global p2ChoiceText

                if interaction.user == opponent:
                    p2Choice = 0
                    p2ChoiceText = "🐘 Rock"
                    p2Message = "Selection made"
                elif interaction.user == ctx.author:
                    p1Choice = 0
                    p1ChoiceText = "🐘 Rock"
                    p1Message = "Selection made"
                
                embed = embedCreator(p1Message, p2Message)
                
                await interaction.message.edit(embed=embed)
                await interaction.response.defer()

            
            async def paperbuttonCallback(interaction):
                if interaction.user not in playerList:
                    await interaction.response.send_message(content="You can't interact with the buttons.", ephemeral=True)
                    return          

                global p1Message
                global p2Message

                
                global p1Choice
                global p2Choice

                
                global p1ChoiceText
                global p2ChoiceText

                if interaction.user == opponent:
                    p2Choice = 1
                    p2ChoiceText = "📄 Paper"
                    p2Message = "Selection made"
                elif interaction.user == ctx.author:
                    p1Choice = 1
                    p1ChoiceText = "📄 Paper"
                    p1Message = "Selection made"
                
                embed = embedCreator(p1Message, p2Message)
                await interaction.message.edit(embed=embed)
                await interaction.response.defer()



            async def scissorsbuttonCallback(interaction):
                if interaction.user not in playerList:
                    await interaction.response.send_message(content="You can't interact with the buttons.", ephemeral=True)
                    return
                
                global p1Message
                global p2Message

                
                global p1Choice
                global p2Choice

                global p1ChoiceText
                global p2ChoiceText


                if interaction.user == opponent:
                    p2Choice = 2
                    p2ChoiceText = "✂️ Scissors"
                    p2Message = "Selection made"
                elif interaction.user == ctx.author:
                    p1Choice = 2
                    p1ChoiceText = "✂️ Scissors"
                    p1Message = "Selection made"
                
                embed = embedCreator(p1Message, p2Message)
                await interaction.message.edit(embed=embed)
                await interaction.response.defer()



            rockButton.callback = rockbuttonCallback
            paperButton.callback = paperbuttonCallback
            scissorsButton.callback = scissorsbuttonCallback

            response1 = await self.bot.wait_for('interaction', check=check2)
            playerList.remove(response1.user)
            response2 = await self.bot.wait_for('interaction', check=check2)

            embed = embedCreator(p1ChoiceText, p2ChoiceText)
            def getwinner(p1, p2):
                if (p1+1) % 3 == p2:
                    return 2
                elif p1 == p2:
                    return 0
                else:
                    return 1
                    
            await ctx.send(embed=embed)

            winner = getwinner(p1Choice, p2Choice)

            if winner == 2:
                await ctx.reply(f"{opponent.mention} won **{amount}** crystals.")
                addCrystals(opponent.id, int(amount) * 2)
            elif winner == 1:
                await ctx.reply(f"{ctx.author.mention} won **{amount}** crystals.")
                addCrystals(ctx.author.id, int(amount) * 2) 
            else:
                await ctx.reply("Nobody won.")

            
        elif str(reaction.emoji) == no:
            await ctx.reply("Opponent did not accept.")

async def setup(bot):
    await bot.add_cog(rps(bot))
