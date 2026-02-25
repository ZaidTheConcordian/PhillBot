import discord
from discord import app_commands
from discord.ext import commands
from philerfunctions import *
from random import randint, shuffle



class scratches(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.command()
    async def scratch(self, ctx):
        authorid = ctx.author.id

        profile = getUserValues(authorid)

        if profile is None:
            await ctx.reply("You dont have a profile.")
            return
        
        crystals = profile["crystals"]

        if crystals >= 5000:
            await ctx.reply("You have reached the limit of 5k crystals. Leave some for the rest greedy muffin.")
            return


        if crystals < 200:
            await ctx.reply("You dont have enough crystals")
            return

        guild = ctx.message.guild
        category = discord.utils.get(ctx.guild.categories, name="GAME MODES")

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(send_messages=False),
            ctx.author: discord.PermissionOverwrite(send_messages=True),
            self.bot.user: discord.PermissionOverwrite(send_messages=True)
        }

        channel = await guild.create_text_channel(f"{ctx.author.name}-scratch", category=category, overwrites=overwrites)
        await ctx.reply(f"Created your Scratch channel {channel.mention}")


        async def scratchGame():
            elements = list("💎💰🎲💼💳")
            elementsInGame = []
            while len(elementsInGame) < 3:
                randomElement = choice(elements)
                if randomElement not in elementsInGame:
                    elementsInGame.append(randomElement)

            elementsInGame *= 3
            shuffle(elementsInGame)

            gameboard = [elementsInGame[i::3] for i in range(3)]

            blackboard = ["🟦" for x in range(3)] * 3

            blackboard = [blackboard[i::3] for i in range(3)]

            print(gameboard)


            translateDict = {
                "a": 0,
                "b": 1,
                "c": 2
            }

            async def sendCode():
                dms = await ctx.author.create_dm()
                value = choice([-2000, -1000, -600, -400, 400, 600, 1000, 2000])
                code = generateCode(value)
                await dms.send(f"A random code for you!\n{code}")
                return ""




            def sendArray():
                customIndicators = ["1⃣", "2⃣", "3⃣"]
                text = "☁️:regional_indicator_a::regional_indicator_b::regional_indicator_c:\n"
                for index, row in enumerate(blackboard):

                    text += customIndicators[index]
                    for element in row:
                        text += element
                    text += "\n"
                
                return text


            def translateUserInput(userinput):
                y = int(userinput[1]) - 1
                x = userinput[0]
                x = translateDict[x]

                return y, x
                

            def flipCard(y, x):
                return gameboard[y][x]

            def overrideBlackboard(y, x):
                blackboard[y][x] = gameboard[y][x]

            def checkWin():
                for key, value in guessDict.items():
                    if value >= 3:
                        return key
                return False
        
            async def keepPlaying():
                msg = await channel.send("Do you want to continue? Crystals or Scratch Tickets will be subtracted\nIf nothing happens, you dont fit the conditions")
                await msg.add_reaction("🟢")
                await msg.add_reaction("🔴")
                validReactions = list("🔴🟢")
                
                def check(reaction, user):
                    userprofile = getUserValues(ctx.author.id)
                    return userprofile["crystals"] >= 400 and str(reaction.emoji) in validReactions and reaction.message.id == msg.id and userprofile["crystals"] <= 5000
                try:
                    reaction, user = await self.bot.wait_for("reaction_add", check=check, timeout=120)

                except asyncio.TimeoutError:
                    await msg.edit(content="**EXPIRED**")
                    await stopGame(channel)
                    return

                crystals = getUserValues(ctx.author.id)["crystals"]
                if str(reaction) == "🟢":
                    await channel.send(f"You now have **{crystals - 200}** Crystals")
                    await scratchGame()
                else:
                    await stopGame(channel)
                    return

            lives = 5
            guessDict = {}
            madeGuesses = []
            subtractCrystals(ctx.author.id, 200)
            while lives > 0:
                try:
                    await channel.send(sendArray())
                    await channel.send(f"\n Scratches Left: **{lives}**")
                    def check(m):
                        options = list("abc")
                        try:
                            int(m.content[1])
                        except:
                            return False
                        return m.channel.id == channel.id and m.author == ctx.author and m.content[0].lower() in options and int(m.content[1]) in [1,2,3] and m.content not in madeGuesses and len(m.content) == 2
                    
                    response = await self.bot.wait_for("message", check=check, timeout=120)
                    madeGuesses.append(response.content.lower())
                    y, x = translateUserInput(response.content.lower())
                    overrideBlackboard(y, x)
                    symbol = flipCard(y, x)
                    try:
                        guessDict[symbol] += 1
                    except:
                        guessDict[symbol] = 1
                    win = checkWin()

                    if win != False:
                        break

                    lives -= 1
                except asyncio.TimeoutError:
                    await channel.send("User did not make a decision. Closing game..")
                    await stopGame(channel)
        
            await channel.send(sendArray())

            if lives <= 0:
                await channel.send("Game over")
                await keepPlaying()
                return
            
            manager = idManager(ctx.author.id)

            def CrystalPrice():
                return manager.add(choice((400, 600, 800, 1000)))
            def RewardPrice():
                return manager.addInventoryItem("rewards", randint(1, 2))
            def DicePrice():
                return manager.addInventoryItem("guessGames", randint(1, 3))
            def LootboxPrice():
                return manager.addInventoryItem("lootboxes", randint(1, 3))

            prizeDict = {
                "💎": CrystalPrice,
                "💰": RewardPrice,
                "🎲": DicePrice,
                "💼": LootboxPrice,
                "💳": sendCode
                
            }
            if win != "💳":
                winAmount = prizeDict[win]()
            else:
                winAmount = await prizeDict[win]()

            print(winAmount)
            await channel.send(f"You won **{winAmount}** {win}")
            await keepPlaying()

            
        
            

        await scratchGame()

async def setup(bot):
    await bot.add_cog(scratches(bot))