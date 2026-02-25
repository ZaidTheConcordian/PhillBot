import discord
from discord import app_commands
from discord.ext import commands
from philerfunctions import *
import asyncio
from random import shuffle


class Memory(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.command()
    async def memory(self, ctx):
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


        yes = '✔️'
        no = '❌'

        validReactions = ['❌',  '✔️']

        message = await ctx.reply(f"Challenged **{opponent.name}** to Connect Four. Waiting for him/her to accept the match.")


        await message.add_reaction(yes)
        await message.add_reaction(no)

        
        try:
            def check(reaction, user):
                return user == opponent and str(reaction.emoji) in validReactions and reaction.message.id == message.id

            reaction, user = await self.bot.wait_for('reaction_add', timeout=60.0, check=check)

        except asyncio.TimeoutError:
            await ctx.reply("Connect Four offer expired.")
            return
        
        if str(reaction) == yes:
            cangamble = ableToGamble(ctx.author.id, amount)

            if cangamble != True:
                await ctx.reply(f"{ctx.author.mention} doesn't have enough crystals anymore.")
                return

            guild = ctx.message.guild
            category = discord.utils.get(ctx.guild.categories, name="GAME MODES")

            overwrites = {
                guild.default_role: discord.PermissionOverwrite(send_messages=False),
                ctx.author: discord.PermissionOverwrite(send_messages=True),
                opponent: discord.PermissionOverwrite(send_messages=True),
                self.bot.user: discord.PermissionOverwrite(send_messages=True)
            }

            channel = await guild.create_text_channel(f"╠-memory-room-{randrange(1,101)}", category=category, overwrites=overwrites)
            await ctx.reply(f"**{opponent.name}** accepted your match. Go to {channel.mention}")

            symbols = list("💎🏀🎵🍒🌑🌌🌊🌉🌟🌏" * 2)
            shuffle(symbols)

            blackboard = ['🟦' for x in range(4)] * 5

            blackboard = [blackboard[i::5] for i in range(5)]

            gameboard = [symbols[i::5] for i in range(5)]

            converterDic = {
                "A": 0,
                "B": 1,
                "C": 2,
                "D": 3
            }

            def translateUserInput(userinput):
                x = list(userinput)[0].upper()
                y = int(list(userinput)[1]) - 1

                for key, value in converterDic.items():
                    if x == key:
                        x = value
                        break

                return [y, x]

            def GameboardToText(player, *openCards):

                cardPositions = []
                for openCard in openCards:
                    cardPositions.append(translateUserInput(openCard))


                customIndicators = ["1⃣", "2⃣", "3⃣", "4⃣", "5⃣"]
                txt = f'Turn: {player.mention}\n☁️:regional_indicator_a::regional_indicator_b::regional_indicator_c::regional_indicator_d:\n'
                for index, row in enumerate(blackboard):
                    txt += customIndicators[index]
                    for index2, element in enumerate(row):
                        if [index, index2] in cardPositions:
                            txt += f'{gameboard[index][index2]}'
                        else:
                            txt += f"{element}"
                    txt += "\n"


                return txt

            def checkGameActive():
                return len(openPositions) != 20

            def getFlippedCard(y, x):
                return gameboard[y] [x]


            class MemoryPlayer():
                def __init__(self, discord):
                    self.discord = discord
                    self.score = 0

            player1 = MemoryPlayer(ctx.author)
            player2 = MemoryPlayer(opponent)

            playerlist = [player1, player2]

            shuffle(playerlist)

            board = GameboardToText(playerlist[0].discord)
            msg = await channel.send(board)

            openPositions = []

            for player in playerlist:
                subtractCrystals(player.discord.id, int(amount))

            gameActive = True
            while gameActive:
                for player in playerlist:

                    if not gameActive:
                        break

                    scored = True
                    txt = GameboardToText(player.discord)
                    await msg.edit(content=txt)
                    try:
                        def check(m):
                            try:
                                letter = str(m.content[0]).upper() in list("ABCD")
                                number = int(m.content[1]) > 0 and int(m.content[1]) < 6
                                userinput = translateUserInput(m.content.lower())
                            except:
                                return False
                            return m.author == player.discord and m.channel.id == channel.id and len(m.content) == 2 and letter and number and userinput not in openPositions
                        
                        while scored:
                            response = await self.bot.wait_for("message", check=check, timeout=120)
                            txt = GameboardToText(player.discord, response.content)

                            coordinates = translateUserInput(response.content)

                            card1 = getFlippedCard(coordinates[0], coordinates[1])

                            await msg.edit(content=txt)

                            response2 = await self.bot.wait_for("message", check=check, timeout=120)
                            txt = GameboardToText(player.discord, response2.content, response.content)

                            coordinates2 = translateUserInput(response2.content)

                            card2 = getFlippedCard(coordinates2[0], coordinates2[1])

                            await msg.edit(content=txt)

                            if card1 == card2:
                                player.score += 1
                                blackboard[coordinates[0]][coordinates[1]] = "⬛"
                                blackboard[coordinates2[0]][coordinates2[1]] = "⬛"
                                openPositions.append(coordinates)
                                openPositions.append(coordinates2)
                                txt = GameboardToText(player.discord)
                                await msg.edit(content=txt)

                                gameActive = checkGameActive()
                                if not gameActive:
                                    break


                            else:
                                await asyncio.sleep(5)
                                scored = False
                            
                            await channel.delete_messages([discord.Object(id=response.id)])
                            await channel.delete_messages([discord.Object(id=response2.id)])


                    except asyncio.TimeoutError:
                        await channel.send(f"{player.discord.mention} did not make a selection")
                        if player == player1:
                            await channel.send(f"{player2.discord.mention} won **{amount}** crystals.")
                        else:
                            await channel.send(f"{player1.discord.mention} won **{amount}** crystals.")
                        await stopGame(channel)
                        return
            
            for player in playerlist:
                await channel.send(f"**{player.discord.name}**: {player.score}")

            amount *= 2
            if player1.score == player2.score:
                await channel.send("Both players achieved the same score. Nobody won")
            elif player1.score > player2.score:
                await channel.send(f"{player1.discord.mention} won {amount} crystals")
                addCrystals(player1.discord.id, amount)
            else:
                await channel.send(f"{player2.discord.mention} won {amount} crystals")
                addCrystals(player2.discord.id, amount)
            
            await stopGame(channel)

async def setup(bot):
    await bot.add_cog(Memory(bot))