import discord
from discord import app_commands
from discord.ext import commands
from philerfunctions import *
from random import randint, shuffle
import asyncio
import requests
import string

class hangman(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.command()
    async def hangman(self, ctx):

        try:
            amount = int(ctx.message.content.split(' ')[2])
            amount = 0
            await ctx.reply("Playing for 0 crystals.")
            maxLives = 4
        except:
            amount = 400
            maxLives = 4

        bot = self.bot
        class hangmanGame(Gamemode):
            def __init__(self):
                super().__init__("Hangman", amount, ctx, bot, ctx.author)

            async def joinMethod(self):
                return await self.sendJoinRequest(1, 5)
            
            async def gamemode(self):
                channel = self.channel
                players = self.participants
                word_site = "https://www.mit.edu/~ecprice/wordlist.10000"
                response = requests.get(word_site)
                WORDS = response.content.splitlines()

                ChosenWord = choice(WORDS)

                word = ChosenWord.decode("utf-8") 

                while len(word) <= 3:
                    ChosenWord = choice(WORDS)

                    word = ChosenWord.decode("utf-8") 

                xd = getWord()

                if xd != None:
                    word = xd

                print(word)

                def embedCreator(word, guesses, level):

                    levelURLs = [
                        "https://cdn.discordapp.com/attachments/962400995302842458/1056607818347708506/lvl0.png",
                        "https://cdn.discordapp.com/attachments/962400995302842458/1056607837687652392/lvl2.png",
                        "https://cdn.discordapp.com/attachments/962400995302842458/1056607851407233044/lvl4.png",
                        "https://cdn.discordapp.com/attachments/962400995302842458/1056607888367423558/lvl8.png",
                        "https://cdn.discordapp.com/attachments/962400995302842458/1056607909980672040/lvl10.png"
                    ]

                    embed = discord.Embed(title="Hangman", color=discord.Color.blue())
                    embed.add_field(name=word, value=f"Letters: {guesses}")
                    embed.set_thumbnail(url=f"{levelURLs[level]}")
                    embed.set_footer(text="type '!' infront of the word to make a word guess")
                    return embed


                gameactive = True


                guesses = ''
                wordToList = list(word)
                guessedword = []
                for x in wordToList:
                    guessedword.append('-')
                level = 0

                lol = ''.join(guessedword)
                print(lol)
                embed = embedCreator(lol, " ", 0)
                await channel.send(embed=embed)

                won = False
                playerswitch = 0


                async def extraTimer(player):
                    await asyncio.sleep(20)
                    await channel.send(f"{player.mention} hurry up. You have 10s left.")

                for player in players:
                    subtractCrystals(player.id, self.crystals)


                while gameactive:
                    try:
                        if level == maxLives:
                            await channel.send(f"Game over. The word was **{word}**. You all lost **{amount * 0.5}** crystals.")
                            for gamer in players:
                                subtractCrystals(gamer.id, round(amount * 0.5))
                            await self.rematch()
                            return

                        if playerswitch > len(players) - 1:
                            playerswitch = 0

                        chosenPlayer = players[playerswitch]

                        def check(m):
                            return m.author == chosenPlayer and m.content[0] == '!' and m.channel.id == channel.id or m.author == chosenPlayer and len(m.content) == 1 and m.content in string.ascii_letters and m.channel.id == channel.id

                        await channel.send(f"{chosenPlayer.mention} it's your turn!")

                        #task = self.bot.loop.create_task(extraTimer(chosenPlayer))
                        response = await self.bot.wait_for('message', check=check, timeout=20.0)
                        #task.cancel()

                        while response.content.upper() in guesses:
                            await channel.send("You already guessed that letter.")
                            response = await self.bot.wait_for('message', check=check, timeout=10.0)
                        
                        if response.content.lower() [0] != '!':
                            guesses += str(response.content.upper()) + " "

                        wordGuess = False
                        if response.content.lower() [0] == '!':
                            response.content = response.content.replace('!', '')
                            wordGuess = True
                            if response.content.lower() == word.lower():
                                await channel.send(f"Word guessed! The word was **{word}**")
                                won = True
                                break
                            else:
                                level += 1
                                await channel.send("This was a **wrong** guess!")

                        def checkLetter(guessedletter):
                            positions = []
                            for pos, letter in enumerate(wordToList):
                                if guessedletter == letter:
                                    positions.append(pos)

                            if len(positions) == 0:
                                return False
                            
                            return positions



                        if wordGuess == False:
                            positions = checkLetter(response.content.lower())
                            if positions != False:
                                for position in positions:
                                    guessedword[position] = response.content.lower()
                            
                                await channel.send("This was a **correct** guess!")

                            else:
                                level += 1
                                await channel.send("This was a **wrong** guess!")
                        
                        playerswitch += 1
                        joinedword = ''.join(guessedword)
                        if joinedword == word:
                            await channel.send(f"Word guessed! The word was **{word}**")
                            won = True
                            break
                        embed = embedCreator(joinedword, guesses, level)
                        await channel.send(embed=embed)

                    except:
                        await channel.send(f"{chosenPlayer.mention} did not make a selection and lost **{amount * 0.5}** crystals. Skipped the turn")
                        subtractCrystals(chosenPlayer.id, round(amount * 0.5))
                        playerswitch += 1


                if won:
                    winners = ''
                    for player in players:
                        addCrystals(player.id, amount * 2)
                        winners += player.name + " "
                    
                    await channel.send(f"**{winners}** won **{amount * 2}** crystals.")
                    await self.rematch()

        await hangmanGame().start()


        


async def setup(bot):
    await bot.add_cog(hangman(bot))