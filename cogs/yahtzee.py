import json
import time
from discord.ext import commands
from philerfunctions import *
from random import randint, shuffle
import asyncio
import threading

class yahtzeePlayer():
    def __init__(self, discord):
        self.discord = discord

        self.aces = 0
        self.twos = 0
        self.threes = 0
        self.fours = 0
        self.fives = 0
        self.sixes = 0

        self.toak = 0
        self.foak = 0
        self.fullHouse = 0
        self.smallStraight = 0
        self.LargeStraight = 0
        self.yahtzee = 0
        self.chance = 0

        self.inDict = {
            "Aces": self.aces,
            "Twos": self.twos,
            "Threes": self.threes,
            "Fours": self.fours,
            "Fives": self.fives,
            "Sixes": self.sixes,
            "Three of a kind": self.toak,
            "Four of a kind": self.foak,
            "Full House": self.fullHouse,
            "Small straight": self.smallStraight,
            "Large straight": self.LargeStraight,
            "Yahtzee": self.yahtzee,
            "Chance": self.chance


        }


    def getTotalScore(self):
        score = 0
        for key, value in self.inDict.items():
            score += value            
        
        return score

    def rollDice(self):
        diceList = []
        for x in range(5):
            diceList.append(randint(1, 6))
        
        return diceList

class yahtzee(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_ready(self):
        print("Loaded id command")
    

    @commands.command()
    async def yahtzee(self, ctx):
        try:
            opponent = self.bot.get_user(pingToID(ctx.message.content.split(' ') [2]))
            amount = int(ctx.message.content.split(' ') [3])
        except:
            await ctx.reply("Something went wrong. Try again")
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

        message = await ctx.reply(f"Challenged **{opponent.name}** to Yahtzee. Waiting for him/her to accept the match.")


        await message.add_reaction(yes)
        await message.add_reaction(no)


        try:
            def check(reaction, user):
                return user == opponent and str(reaction.emoji) in validReactions

            reaction, user = await self.bot.wait_for('reaction_add', timeout=60.0, check=check)

        except asyncio.TimeoutError:
            await ctx.reply("Yahtzee offer expired.")
            return
        

        if str(reaction.emoji) == yes:

            player1 = yahtzeePlayer(ctx.author)
            player2 = yahtzeePlayer(opponent)

            playerList = [player1, player2]

            discordProfileList = [ctx.author, opponent]

            shuffle(playerList)

            guild = ctx.message.guild
            category = discord.utils.get(ctx.guild.categories, name="PUGS")

            overwrites = {
                guild.default_role: discord.PermissionOverwrite(send_messages=False),
                ctx.author: discord.PermissionOverwrite(send_messages=True),
                opponent: discord.PermissionOverwrite(send_messages=True),
                self.bot.user: discord.PermissionOverwrite(send_messages=True)
            }

            channel = await guild.create_text_channel("yahtzee-room", category=category, overwrites=overwrites)
            await ctx.reply(f"**{opponent.name}** accepted your match. Go to {channel.mention}")
        

            def diceEmbed(dices, rerolls, player):
                print("Creating dice Embed")
                embed = discord.Embed(title="Yahtzee!", color=discord.Color.green())
                dices = map(str, dices)
                textDices = ' '.join(dices)
                embed.add_field(name=f"{player.discord.name}'s dices", value=f"🎲 {textDices}")
                embed.set_thumbnail(url=f"{player.discord.avatar}")
                embed.set_footer(text=f"{rerolls} rerolls left.")
                
                return embed
                

            def scoreboardCreator(profile):
                embed = discord.Embed(title=f"{profile.discord.name}'s Scores", color=discord.Color.purple())
                for key, value in profile.inDict.items():
                    embed.add_field(name=f"{key}", value=f"{value}")

                currentScore = profile.getTotalScore()
                embed.set_thumbnail(url=profile.discord.avatar)
                embed.set_footer(text=f"Current Score: {currentScore}")
                return embed

            def makeFirstLetterCapital(word):
                word = list(word)

                word[0] = word[0].upper()

                x = ''.join(word) 

                return x
            
            def addNumberOfDices(number, dices):
                score = 0
                print(dices)
                for dice in dices:
                    if dice == number:
                        score += dice
                
                return score


            def XofAKind(dices): #gibt die zahl zurück, die am öftesten vorkommt und wie oft
                count = {}
                for item in dices:
                    count[item] = dices.count(item)

                maxedCount = max(count.values())
                
                for key, value in count.items():
                    if value == maxedCount:
                        return key, maxedCount


            def checkGuiltyKinds(player, dices, key, correctAmount, value):
                print(dices)
                number, amount = XofAKind(dices)
                print(number, amount)
                if amount == correctAmount:
                    if player.inDict[key] <= 0:
                        if value == None:
                            score = sum(dices)
                        else:
                            score = value
                        
                        player.inDict[key] = score
                        print("sucess")
                        return True
                    else:
                        return False


            def checkFullHouse(player, dices):

                if player.inDict["Full House"] > 0:
                    return False

                numbers = []
                for dice in dices:
                    if dice not in numbers:
                        numbers.append(dice)

                if len(numbers) != 2:
                    return False

                x1 = numbers[0]
                x2 = numbers[1]

                num1 = dices.count(x1)
                num2 = dices.count(x2)

                player.inDict["Full House"] = 25

                return num1 + num2 == 5


            def smallstraight(player, dices):

                if player.inDict["Small straight"] > 0:
                    return False
                
                if set([1,2,3,4]).issubset(set(dices)) or set([2,3,4,5]).issubset(set(dices)) or set([3,4,5,6]).issubset(set(dices)):
                    player.inDict["Small straight"] = 30
                    return True

                return False

            def largeStraight(player, dices):

                if player.inDict["Large straight"] > 0:
                    return False
                
                if dices in [[1,2,3,4,5], [2,3,4,5,6]]:
                    player.inDict["Large staight"] = 40
                    return True
                
                return False


            def keepDices(indexes, dices):
                newDices = player.rollDice()
                print(newDices)
                for num in indexes:
                    newDices[num - 1] = dices[num - 1]
                    print(newDices, dices)
                
                return newDices

            gameActive = True
            selections = ['roll', 'aces', 'twos', 'threes', 'fours', 'fives', 'sixes',
                            'three of a kind', 'four of a kind', 'full house', 'small straight', 'large straight', 'yahtzee', 'chance', 'give up', 'keep']
            
            justNumbers = {
                "Aces": 1,
                "Twos": 2,
                "Threes": 3,
                "Fours": 4,
                "Fives": 5,
                "Sixes": 6,
            }


            print(justNumbers)
            while gameActive:
                for player in playerList:
                    try:
                        rerollsLeft = 2

                        try:
                            p1 = playerList[0]
                            p2 = playerList[1]
                        except:
                            p1 = player
                            p2 = player


                        def check(m):
                            return m.author == player.discord and m.content.lower() in selections and m.channel.id == channel.id or m.channel.id and m.content.lower() == "scoreboard" or m.author == player.discord and m.content.lower().split(' ')[0] == "keep" and m.channel.id == channel.id

                        dices = player.rollDice()
                        print(dices)
                        embed = diceEmbed(dices, rerollsLeft, player)
                        await channel.send(embed=embed)
                        await channel.send(f"Your turn {player.discord.mention}")
                        valid = False
                        indexes = []
                        while not valid:
                            response = await self.bot.wait_for('message', check=check, timeout=120.0)

                            loweredResponse = response.content.lower()

                            print(loweredResponse)

                            if loweredResponse == 'roll' and rerollsLeft > 0:
                                rerollsLeft -= 1
                                #dices = player.rollDice()
                                print("INDEX", indexes)
                                dices = keepDices(indexes, dices)
                                print("NEW DICE", dices)
                                embed = diceEmbed(dices, rerollsLeft, player)
                                await channel.send(embed=embed)

                            elif loweredResponse == 'roll' and rerollsLeft <= 0:
                                await channel.send("You can't reroll again.")

                            elif makeFirstLetterCapital(loweredResponse) in justNumbers:
                                playerScores = player.inDict


                                for key, value in justNumbers.items():
                                    if key == makeFirstLetterCapital(loweredResponse):
                                        if playerScores[key] <= 0:
                                            score = addNumberOfDices(value, dices)
                                            player.inDict[key] = score
                                            valid = True
                        

                            elif loweredResponse == "three of a kind":
                                valid = checkGuiltyKinds(player, dices, "Three of a kind", 3, None)
                            
                            elif loweredResponse == "four of a kind":
                                valid = checkGuiltyKinds(player, dices, "Four of a kind", 4, None)

                            elif loweredResponse == "yahtzee":
                                valid = checkGuiltyKinds(player, dices, "Yahtzee", 5, 50)

                            elif loweredResponse == "scoreboard":
                                if response.author == p1.discord:
                                    s = scoreboardCreator(p1)
                                else:
                                    s = scoreboardCreator(p2)
                                await channel.send(embed=s)

                            elif loweredResponse == "chance":
                                if player.inDict["Chance"] <= 0:
                                    score = sum(dices)
                                    player.inDict["Chance"] = score
                                    valid = True
                            
                            elif loweredResponse == "small straight":
                                valid = smallstraight(player, dices)

                            elif loweredResponse == "large straight":
                                valid = largeStraight(player, dices)

                            elif loweredResponse == "full house":
                                valid = checkFullHouse(player, dices)

                            elif loweredResponse == "give up":
                                valid = True

                                if response.author == p1.discord:
                                    playerList.remove(p1)
                                else:
                                    playerList.remove(p2)
                                await channel.send(f"{player.discord.mention} gave up.")

                            elif "keep" in loweredResponse:
                                slicedMessage = loweredResponse.split(' ')
                                indexes = slicedMessage[1:]
                                indexes = list(map(int, indexes))
                                print(indexes)
                                await channel.send("Keeping Dices")


                            if not valid and rerollsLeft <= 0:
                                await channel.send(f"You can't enter: `{response.content}`")



                        s1 = scoreboardCreator(p1)
                        s2 = scoreboardCreator(p2)

                    except asyncio.TimeoutError:
                        await channel.send(f"{player.discord.mention} did not make a choice.")

                if len(playerList) == 0:
                    gameActive = False


            if player1.getTotalScore() == player2.getTotalScore():
                await channel.send(f"You both scored **{player1.getTotalScore()}** means there is no winner.")
            elif player1.getTotalScore() > player2.getTotalScore():
                await channel.send(f"{player1.discord.mention} won **{amount}** crystals by achieving a score of {player1.getTotalScore()}.")
            else:
                await channel.send(f"{player2.discord.mention} won **{amount}** crystals by achieving a score of {player2.getTotalScore()}.")

            await stopGame(channel)
            
async def setup(bot):
    await bot.add_cog(yahtzee(bot))