import discord
from discord import app_commands
from discord.ext import commands
from philerfunctions import *
from random import randint, shuffle
import asyncio

class philJackPlayer():
    def __init__(self, name: str, mention, number, id, discord):
        self.name = name
        self.mention = mention
        self.deck = "🃏 " + str(number)
        self.value = number
        self.id = id
        self.discord = discord
    
    def hit(self):
        number = randint(1, 10)
        self.deck += " " + str(number)
        self.value += number


class philjack(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    

    @commands.command(aliases=["blackjack"])
    async def philjack(self, ctx, opponent, amount: int):

        async def blackjack(amount, parsedChannel=None):
                cangamble = ableToGamble(ctx.author.id, amount)

                cangamble2 = ableToGamble(opponent.id, amount)

                if cangamble != True:
                    await ctx.reply(f"{ctx.author.mention} doesn't have enough crystals anymore.")
                    return

                elif cangamble2 != True:
                    await ctx.reply(f"{opponent.mention} doesn't have enough crystals anymore.")
                    return                  

                player1 = philJackPlayer(ctx.author.name, ctx.author.mention, randint(1, 10), ctx.author.id, ctx.author)
                player2 = philJackPlayer(opponent.name, opponent.mention, randint(1, 10), opponent.id, opponent)

                playerList = [player1, player2]

                shuffle(playerList)

                guild = ctx.message.guild
                category = discord.utils.get(ctx.guild.categories, name="GAME MODES")

                overwrites = {
                    guild.default_role: discord.PermissionOverwrite(send_messages=False),
                    ctx.author: discord.PermissionOverwrite(send_messages=True),
                    opponent: discord.PermissionOverwrite(send_messages=True),
                    self.bot.user: discord.PermissionOverwrite(send_messages=True)
                }

                channel = await guild.create_text_channel("╠-philjack-room", category=category, overwrites=overwrites)
                if parsedChannel is None:
                    await ctx.reply(f"**{opponent.name}** accepted your match. Go to {channel.mention}")
                else:
                    await parsedChannel.send(f"**{opponent.name}** accepted your match. Go to {channel.mention}")

                def createEmbed(p1, p2):
                    starterEmbed = discord.Embed(title=f"{p1.name} vs {p2.name}", color=discord.Color.red())
                    starterEmbed.add_field(name=f"🔴 {p1.name}'s deck ({p1.value})", value=f"{p1.deck}", inline=False)
                    starterEmbed.add_field(name=f"⚫ {p2.name}'s deck ({p2.value})", value=f"{p2.deck}", inline=False)
                    starterEmbed.set_footer(text="hit = draw a card | stand = end round")
                    return starterEmbed
                
                starterEmbed = createEmbed(playerList[0], playerList[1])
                await channel.send(embed=starterEmbed)
                subtractCrystals(ctx.author.id, int(amount))
                subtractCrystals(opponent.id, int(amount))

                endGame = False
                for player in playerList:

                    if endGame:
                        break

                    await channel.send(f"{player.mention} it's your turn")
                    gameActive = True





                    while gameActive:
                        try:
                            def check(m):
                                return m.author.name == player.name and m.channel.id == channel.id and m.content.lower() in ["hit", "stand"]
                    
                            response = await self.bot.wait_for('message', check=check, timeout=120.0)

                            if response.content.lower() == "hit":
                                player.hit()
                            
                            elif response.content.lower() == "stand":
                                gameActive = False

                            starterEmbed = createEmbed(playerList[0], playerList[1])
                            await channel.send(embed=starterEmbed)

                            if player.value == 21:
                                endGame = True
                                gameActive = False
                            
                            elif player.value > 21:
                                endGame = True
                                gameActive = False


                        except asyncio.TimeoutError:
                            await channel.send(f"{player.name} did not make a selection and lost.")
                            player.value = 0
                            endGame = True
                            gameActive = False
                

                amount = int(amount) * 2

                if player1.value == 21:
                    await channel.send(f"{player1.mention} won **{amount}** crystals!")
                    addCrystals(player1.id, int(amount))
                    score = bjScoreManager(player1.discord, player2.discord, player1.id)

                elif player2.value == 21:
                    await channel.send(f"{player2.mention} won **{amount}** crystals!")
                    addCrystals(player2.id, int(amount))
                    score = bjScoreManager(player1.discord, player2.discord, player2.id)


                elif player1.value > 21:
                    await channel.send(f"{player2.mention} won **{amount}** crystals!")
                    addCrystals(player2.id, int(amount))
                    score = bjScoreManager(player1.discord, player2.discord, player2.id)


                elif player2.value > 21:
                    await channel.send(f"{player1.mention} won **{amount}** crystals!")
                    addCrystals(player1.id, int(amount))
                    score = bjScoreManager(player1.discord, player2.discord, player1.id)

                
                elif player1.value > player2.value:
                    await channel.send(f"{player1.mention} won **{amount}** crystals!")
                    addCrystals(player1.id, int(amount))
                    score = bjScoreManager(player1.discord, player2.discord, player1.id)
                                
                elif player2.value > player1.value:
                    await channel.send(f"{player2.mention} won **{amount}** crystals!")
                    addCrystals(player2.id, int(amount))
                    score = bjScoreManager(player1.discord, player2.discord, player2.id)
                    

                elif player1.value == player2.value:
                    await channel.send("Nobody won.")
                    amount = amount / 2
                    addCrystals(player1.id, int(amount))
                    addCrystals(player2.id, int(amount))


                try:
                    player1 = self.bot.get_user(score["players"][0])
                    player2 = self.bot.get_user(score["players"][1])

                    score1 = score[str(player1.id)]
                    score2 = score[str(player2.id)]

                    embed = discord.Embed(title=f"🃏 {player1.name} ({score1}) vs {player2.name} ({score2}) 🃏", color=discord.Color.red())

                    await channel.send(embed=embed)
                except:
                    pass

                global publicChannel
                publicChannel = channel

                await rematch(ctx.author, opponent, channel, self.bot, self.philjack(ctx, opponent, defaultAmount))



        defaultAmount = amount

        try:
            opponent = self.bot.get_user(pingToID(opponent))
        except:
            global publicChannel
            await blackjack(amount, parsedChannel=publicChannel)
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


        yes = '✔️'
        no = '❌'

        validReactions = ['❌',  '✔️']

        message = await ctx.reply(f"Challenged **{opponent.name}** to Phil Jack. Waiting for him/her to accept the match.")


        await message.add_reaction(yes)
        await message.add_reaction(no)

        
        try:
            def check(reaction, user):
                return user == opponent and str(reaction.emoji) in validReactions

            reaction, user = await self.bot.wait_for('reaction_add', timeout=60.0, check=check)

        except asyncio.TimeoutError:
            await ctx.reply("Phil Jack offer expired.")
            return
        
        
        if str(reaction.emoji) == yes:
            

            await blackjack(amount)

        elif str(reaction.emoji) == no:
            await ctx.reply(f"{opponent.name} did not accept your match.")

async def setup(bot):
    await bot.add_cog(philjack(bot))