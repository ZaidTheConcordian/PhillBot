import discord
from discord.ext import commands
from discord import app_commands
from philerfunctions import *
from random import randint, random


class party(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_ready(self):
        print("Loaded inventory command")
    

    @commands.command()
    async def party(self, ctx):
        global crystalpool
        crystalpool = 0
        guild = ctx.message.guild
        category = discord.utils.get(ctx.guild.categories, name="GAME MODES")

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(send_messages=False),
            self.bot.user: discord.PermissionOverwrite(send_messages=True)
        }
        channel = await guild.create_text_channel(f"╠-partygames-{randint(1,100)}", category=category, overwrites=overwrites)
        await ctx.reply(f"Created new channel {channel.mention}")
        
        viewUI = discord.ui.View()
        joinButton = discord.ui.Button(style=discord.ButtonStyle.green, label="Join (400 Crystals)")

        participants = []


            

        viewUI.add_item(joinButton)


        def starterEmbed(playerlist):

            playermentions = ''
            for profile in playerlist:
                playermentions += profile.mention + "\n"

            embed = discord.Embed(color=discord.Color.green(), title="Party Games Lobby")
            try:
                embed.add_field(name="Players", value=f"{playermentions}", inline=False)
            except:
                embed.add_field(name="Players", value=f"{playermentions}", inline=False)
            embed.add_field(name="Count", value=f"{len(playerlist)}/5")
            embed.add_field(name="Requires", value="≥3")
            embed.set_footer(text=f"Requested by {ctx.author.name}", icon_url=f"{ctx.author.avatar}")

            return embed
        
        joinEmbed = starterEmbed(participants)
        joinInterface = await channel.send(embed=joinEmbed, view=viewUI)

        async def joinButtonCallback(interaction: discord.Interaction):
            profile = getUserValues(interaction.user.id)
            if profile["crystals"] < 400:
                await interaction.response.send_message("You dont have enough crystals.", ephemeral=True)
                return
            elif interaction.user in participants:
                await interaction.response.send_message("You are already participating.", ephemeral=True)
                return
            else:
                participants.append(interaction.user)
                await interaction.response.send_message("Successfully joined the game.", ephemeral=True)
                global crystalpool
                crystalpool += 400
                overwrites[interaction.user] = discord.PermissionOverwrite(send_messages=True)
                joinEmbed = starterEmbed(participants)
                await joinInterface.edit(view=viewUI, embed=joinEmbed)

        joinButton.callback= joinButtonCallback

        def gameTitleText(title):
            return ("----------------------------------\n"
                     f"            **{title}**           \n"
                     "----------------------------------")


        def scoreboardCreator(scoredic):
            embed = discord.Embed(color=discord.Colour.blurple(), title="Scoreboard")
            sortedDic = dict(sorted(scoredic.items(), key=lambda x: x[1], reverse=True))
            loser = list(sortedDic)[-1]

            for player in participants:
                print(player.name)
                if player.name == loser:
                    participants.remove(player)
                    print(loser, "got excluded from the game")

            print(sortedDic, loser)
            counter = 1
            for key, value in sortedDic.items():
                embed.add_field(name=f"{counter}. {key}", value=f"{value}")
                counter += 1
            return embed, loser


        async def startTimer():
            counter = 60
            while counter > 0 and len(participants) < 6:
                await asyncio.sleep(1)
                counter -= 1
            await joinInterface.delete()

            if len(participants) <= 2:
                print(len(participants))
                await channel.send("There are not enough players.")
                await stopGame(channel)
                return

            return True
        
        task = self.bot.loop.create_task(startTimer())
        if not task.done():
            await task
        value = task.result()
        

        async def higherLowerGame():

            title = gameTitleText("Higher, lower Game")

            await channel.send(title)
            await channel.send('**How does it work?**\n'
            'You will get a number between 1 and 100. You have to decide whether the next number is going to be higher or lower.\n'
            'For each correct guess you will get a point. The person with the lowest score will be removed from the game.')

            await asyncio.sleep(10)

            def embedCreator(player, num1):
                embed = discord.Embed(color=discord.Color.red(), title="Higher Lower Game", description=f"Currently playing: {player.mention}")
                embed.add_field(name="Current number", value=f"{num1}")
                embed.add_field(name="Next number", value="?", inline=False)
                embed.set_footer(text="Type higher or lower")
                return embed


            scores = {}
            for player in participants:
                scores[player.name] = 0
            
            gameActive = True
            while gameActive:
                for player in participants:
                    playerNum = randint(1, 100)
                    print("Rolled playerNum", playerNum)
                    playing = True
                    while playing:
                        embed = embedCreator(player, playerNum)
                        await channel.send(embed=embed)
                        try:
                            def check(m):
                                return m.channel.id == channel.id and m.author.id == player.id and m.content.lower() in ["higher", "lower"]
                            response = await self.bot.wait_for('message', check=check, timeout=60.0)
                            newNum = randint(1, 100)
                            print("NEW NUM", newNum)
                            if response.content.lower() == "higher":
                                if newNum > playerNum:
                                    await channel.send("This was a **correct** guess")
                                    scores[player.name] += 1
                                else:
                                    await channel.send(f"This was an **incorrect** guess. The number was **{newNum}**. Youre out.")
                                    playing = False

                            elif response.content.lower() == "lower":
                                if newNum < playerNum:
                                    await channel.send("This was a **correct** guess")
                                    scores[player.name] += 1
                                else:
                                    await channel.send(f"This was an **incorrect** guess. The number was **{newNum}**. Youre out.")
                                    playing = False
                            playerNum = newNum
                        except asyncio.TimeoutError:
                            await channel.send(f"{player.mention} did not make a selection and got removed from the current game.")
                            playing = False
                gameActive = False

            print(scores)
            scoreboard, loser = scoreboardCreator(scores)
            await channel.send(embed=scoreboard)
            await channel.send(f"{loser} achieved the lowest score and got removed from the game.")



        async def deadlyButtonGame():

            title = gameTitleText("Deadly Button Game")
            await channel.send(title)

            await channel.send("**How does it work?**\n"
            "You have 4 buttons / reaction which you can press. One button is a sussy imposter. If you click that button you will be removed from the game.")

            await asyncio.sleep(10)


            mixedPlayerlist = sorted(participants, key=lambda x: random())
            gameActive = True

            def createText(user):
                return f"{user.mention} select an option. Dont choose the wrong one or you'll get excluded."

            message = await channel.send(f"{mixedPlayerlist[0].mention} select an option. Dont choose the wrong one or you'll get excluded.")
            green = '🟢'
            blue = '🔵'
            red = '🔴'
            yellow = '🟡'

            colors = [green, blue, red, yellow]
            for color in colors:
                await message.add_reaction(color)
            while gameActive:
                for player in mixedPlayerlist:
                    try:
                        text = createText(player)
                        await message.edit(content=text)
                        def check(reaction, user):
                            print(str(reaction))
                            print(user.id, player.id)
                            return str(reaction) in colors and user.id == player.id and reaction.message.id == message.id
                        
                        imposter = choice(colors)
                        print(imposter)
                        reaction, user = await self.bot.wait_for("reaction_add", timeout=60.0, check=check)



                        if str(reaction) == imposter:
                            await channel.send(f"{player.mention} you pressed the wrong button and got removed from the game.")
                            gameActive = False
                            participants.remove(player)
                            break
                        await message.remove_reaction(reaction, user)

                    except asyncio.TimeoutError:
                        await channel.send(f"{player.mention} did not make a selection and got removed from the game.")
                        participants.remove(player)
                        return
            

        async def guessGame():
            title = gameTitleText("Guess the number")

            await channel.send(title)

            await channel.send(f"**How does it work?**\nYou'll play **{len(participants) - 1}** rounds of Guess the number. The winner will get a point.\nThe person with the lowest points will be removed. ")

            await asyncio.sleep(5)
            await channel.send("Get ready...")

            scores = {}
            for player in participants:
                scores[player.name] = 0

            for x in range(len(participants) - 1):
                await asyncio.sleep(5)
                await channel.send(f"Round {x + 1} | Range 1-30")
                randomNumber = str(randint(1, 30))
                print(randomNumber)
                while True:
                    try:
                        def check(m):
                            return m.author in participants and m.channel.id == channel.id
                        
                        response = await self.bot.wait_for("message", timeout=60, check=check)

                        if response.content == randomNumber:
                            await channel.send(f"{response.author.mention} guessed the correct number and earned a point.")
                            scores[response.author.name] += 1
                            print(scores)
                            break
                    except asyncio.TimeoutError:
                        await channel.send("Nobody guessed anything. Closing game...")
                        
            scoreboard, loser = scoreboardCreator(scores)
            await channel.send(embed=scoreboard)
            await channel.send(f"{loser} achieved the lowest score and got removed from the game.")


        async def typeGame():
            title = gameTitleText("Type Game")
            await channel.send(title)
            await channel.send('**How does it work?**\n'
            'You will receive 3 random reversed words. You have to "unreverse" the words and type them in the chat.\n'
            'Once you got it, you are safe but cant participate in the gamemode anymore. The game will be played until 1 person is left. He/She will be removed from the lobby\n'
            '**Example**: ecurb snur olah  -> bruce runs halo')

            await asyncio.sleep(10)
            await channel.send("Get ready...")

            copyParticipants = participants[:]

            word_site = "https://www.mit.edu/~ecprice/wordlist.10000"
            response = requests.get(word_site)
            WORDS = response.content.splitlines()

            print(participants)

            while len(copyParticipants) > 1:

                wordList = []

                for x in range(3):
                    ChosenWord = choice(WORDS)

                    word = ChosenWord.decode("utf-8") 

                    while len(word) <= 3:
                        ChosenWord = choice(WORDS)

                        word = ChosenWord.decode("utf-8") 
                    wordList.append(word)


                text = ""
                for word in wordList:
                    text += word[::-1] + " "

                await channel.send(f"**{text}**")

                try:
                    def check(m):
                        return m.author in copyParticipants and m.channel.id == channel.id and m.content.lower()[::-1][::-1] == ' '.join(wordList)
                    
                    response = await self.bot.wait_for("message", timeout=120.0, check=check)
                    await channel.send(f"{response.author.mention} got the correct words.")
                    copyParticipants.remove(response.author)


                except asyncio.TimeoutError:
                    await channel.send("Nobody entered a guess. Closing game...")
                    break

            await channel.send(f"{copyParticipants[0].mention} did not guess the words and got removed from the game.")
            loser = copyParticipants[0]
            participants.remove(loser)


        async def reactionGame():

            copyParticipants = participants[:]

            title = gameTitleText("Reaction Game")
            await channel.send(title)
            await channel.send("**How does it work?**\n"
            "The bot tells you to react to a message with a named emoji. If someone added the correct reaction it will pick a new one.\n"
            "If you added the correct reaction you are safe. If you didnt manage to react first in all rounds you will be excluded from the game.")
            
            await asyncio.sleep(5)
            await channel.send("Get ready...")

            emojis = list("🎃🍌🍇🌽🥜🍠🍋🌸🌟🍧🎅🎣👖👗👀🐲🐬🐧🤑🤓🤔🔽🔼🔻🔺🔭🔮🔯🔰🔱🔲🔳🔴🔵🔶🔷🔸🔹🔬")

            while len(copyParticipants) > 1:
                randEmoji = choice(emojis)
                msg = await channel.send(f"React to me: {randEmoji}")
                while True:
                    try:
                        def check(reaction, user):
                            print(str(reaction))
                            return str(reaction) == randEmoji and user in copyParticipants and reaction.message.id == msg.id
                        
                        reaction, user = await self.bot.wait_for("reaction_add", timeout=120.0, check=check)
                        await channel.send(f"{user.mention} was the first to add the emoji.")
                        copyParticipants.remove(user)
                        await asyncio.sleep(5)
                        break
                    except asyncio.TimeoutError:
                        await channel.send("Nobody managed to react. Closing game...")
                        return

            loser = copyParticipants[0]
            await channel.send(f"{loser.mention} did not manage to react first. He/She will be removed from the game.")
            participants.remove(loser)
            print(participants)

        async def memoryGame():
            title = gameTitleText("Memory Game")



        gamemodes = [reactionGame, typeGame, guessGame, higherLowerGame, deadlyButtonGame]


        if value:
            mentionString = ''
            for player in participants:
                subtractCrystals(player.id, 400)
                mentionString += player.mention + " "
            await channel.send(f"Game starting. Participants are {mentionString}")
            await channel.edit(overwrites=overwrites)
            while len(participants) != 1:
                gamemode = choice(gamemodes)
                gamemodes.remove(gamemode)
                await gamemode()
            
            for player in participants:
                await channel.send(f"{player.mention} won **{crystalpool}** crystals.")
                addCrystals(player.id, crystalpool)

            await stopGame(channel)

async def setup(bot):
    await bot.add_cog(party(bot))