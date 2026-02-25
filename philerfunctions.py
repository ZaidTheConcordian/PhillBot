import json
import time
from discord.ext import commands
from random import randrange, choice
import discord
import string
import datetime
import asyncio
import bs4
import requests
from abc import ABC, abstractmethod

def addProfileValue(user, value, amount):
    with open("userdata.json", "r") as f:
        data = json.load(f)
    
    for profile in data:
        if profile["userid"] == user:
            profile[value] += amount
            break
    
    with open("userdata.json", "w") as fa:
        json.dump(data, fa, indent=5)



def checkRole(user, role):
    role = discord.utils.get(user.guild.roles, name=role)
    if role in user.roles:
        return True
    else:
        return False

def getUserValues(user):
    with open("userdata.json", "r") as f:
        data = json.load(f)
    

    for username in data:
        if username["userid"] == user:
            return username
    
    return None

def pingToID(user):
    user = user.replace("<","")
    user = user.replace(">","")
    user = user.replace("@","")
    return int(user)


def replaceUserValue(user, aspect, value):
    with open("userdata.json", "r") as f:
        data = json.load(f)
    
    for profile in data:
        if profile["userid"] == user:
            profile[aspect] = value
            break
    
    with open("userdata.json", "w") as f:
        json.dump(data, f, indent=5)

def appendToData(profile):
    with open("userdata.json", "r") as f:
        data = json.load(f)
    
        data.append(profile)
    
    with open("userdata.json", "w") as f:
        json.dump(data, f, indent=5)

def readData(aspect, profile):
    with open("userdata.json", "r") as f:
        data = json.load(f)
    
    for user in data:
        if user[aspect] == profile:
            return user
    
    return None

def addCrystals(user, amount: int):
    with open("userdata.json", "r") as f:
        data = json.load(f)
    
    for profile in data:
        if profile["userid"] == user:
            profile["crystals"] += amount
            break
    
    with open("userdata.json", "w") as fa:
        json.dump(data, fa, indent=5)

def subtractCrystals(user, amount: int):
    addCrystals(user, -amount)

def setCrystals(user, amount: int):
    with open("userdata.json", "r") as f:
        data = json.load(f)
    
    for profile in data:
        if profile["userid"] == user:
            profile["crystals"] = amount
            print(f'Set {amount} crystals to {profile["discordname"]}')
            break
    
    with open("userdata.json", "w") as fa:
        json.dump(data, fa, indent=5)

def readInventoryItem(profile, item):
    with open("userdata.json", "r") as f:
        data = json.load(f)
    
    for x in data:
        if x["userid"] == profile:
            inv = x["inventory"]
            print(inv)
            return inv[item]


def addInventoryItem(profile, item, amount):
    with open("userdata.json", "r") as f:
        data = json.load(f)
    
    for x in data:
        if x["userid"] == profile:
            inv = x["inventory"]
            inv[item] += amount
            print("added items")
            break
    
    with open("userdata.json", "w") as fa:
        json.dump(data, fa, indent=5)


def removeInventoryItem(profile, item, amount):
    with open("userdata.json", "r") as f:
        data = json.load(f)
    
    for x in data:
        if x["userid"] == profile:
            inv = x["inventory"]
            inv[item] -= amount
            print("added items")
            break
    
    with open("userdata.json", "w") as fa:
        json.dump(data, fa, indent=5)

def generateCode(value):


    randomlength = randrange(10, 21)

    letters = string.ascii_letters
    letters += "123456789"

    code = ''
    for x in range(randomlength):
        letter = choice(letters)
        code += letter
    
    information = {"code": code,
                    "value": int(value)}
    
    with open ('redeems.json', 'r') as f:
        data = json.load(f)
        data.append(information)
    
    with open ('redeems.json', 'w') as f:
        json.dump(data, f, indent=3)
    
    return code

def createSnowflake(user):
    if randrange(1, 11) == 3:
        addInventoryItem(user, "racepoints", 1)
        return True
    return False

def addToJackpot(user, ticketamount):
    addInventoryItem(user.id, "tickets", ticketamount)
    with open("jackpotPool.json", 'r') as fa:
        data = json.load(fa)

    for x in range(ticketamount):
        data.append(user.id)

    with open("jackpotPool.json", 'w') as fa:
        json.dump(data, fa)

def syncCrystals():
    with open("userdata.json", "r") as f:
        data = json.load(f)
    
    for profile in data:
        if profile["crystals"] > 5000:
            profile["crystals"] = 5000
            print(f'Synced {profile["discordname"]}s crystals (5000)')
        
        if profile["crystals"] < 0:
            profile["crystals"] = 0
            print(f'Synced {profile["discordname"]}s crystals (0)')

    with open("userdata.json", "w") as fa:
        json.dump(data, fa, indent=5)

def ableToGamble(user, amount):

    profile = getUserValues(user)
    
    if profile is None:
        return "You dont have a profile."
    
    crystals = profile["crystals"]

    if crystals >= 5000 and amount != 0:
        return "You have reached the limit of 5k crystals. Leave some for the rest greedy muffin."
    
    if crystals < amount:
        return "You dont have enough crystals."
    
    if crystals + amount > 5000:
        return f"You cant bet more than **{5000 - crystals}** crystals because you would surpass the limit of 5k."

    return True

def addGambleEarnings(user, amount):
    addProfileValue(user, "gambleEarnings", amount)

def addTotalEarnings(user, amount):
    addProfileValue(user, "totalEarnings", amount)

def addGambleSpendings(user, amount):
    addProfileValue(user, "totalGambled", amount)


def checkAccountAge(ctx):
    creationDate = ctx.author.created_at
    creationDate = creationDate.replace(tzinfo=None)
    currentDate = datetime.datetime.now()

    delta = currentDate - creationDate

    return abs(delta.days)

async def stopGame(channel):
    await channel.send("Game closed. Channel will be deleted in 30s.")
    await asyncio.sleep(30)
    await channel.delete()

def calculateLevelCrystalRel(level):
    if level >= 10:
        return 5000
    
    return 1000 + level * 400


def getWord():
    with open("words.json", "r") as fa:
        wordlist = json.load(fa)
    
    try:
        word = wordlist[0]

        wordlist.remove(word)
    except:
        return

    with open("words.json", "w") as fs:
        json.dump(wordlist, fs)
    
    return word

def getBanner(profileid):
    equippedBanner = None
    with open("userdata.json", "r") as fa:
        data = json.load(fa)
    
    for profile in data:
        if str(profile["userid"]) == str(profileid):
            equippedBanner = profile["equippedBanner"]
            break
    
    with open("bannerlist.json", "r") as fs:
        data = json.load(fs)
    
    for bannerlist in data:
        for key, value in bannerlist.items():
            if key == equippedBanner:
                return value

def changeBanner(profileid, banner):
    with open("userdata.json") as fa:
        data = json.load(fa)
    
    for profile in data:
        if profile["userid"] == profileid:
            profile["equippedBanner"] = banner
            break
    
    with open("userdata.json", "w") as fs:
        json.dump(data, fs, indent=5)

def addBanner(profileid, bannername):
    with open("bannerlist.json", "r") as bl:
        bannerlist = json.load(bl)

    print(bannername)

    if bannername not in bannerlist[0] and bannername not in bannerlist[1]:
        print("Not found")
        return False

    with open("userdata.json", "r") as fa:
        data = json.load(fa)
    
    for profile in data:
        if profile["userid"] == profileid:
            profile["banners"].append(bannername)
            break
    
    with open("userdata.json", "w") as fs:
        json.dump(data, fs, indent=5)
        return True


def addRandomBanner(profileid):
    with open("bannerlist.json", "r") as bl:
        bannerlist = json.load(bl)
    
    lootboxbanners = bannerlist[0]

    bannernames = []
    for key, value in lootboxbanners.items():
        bannernames.append(key)
    
    bannernames.sort()

    profile = getUserValues(profileid)

    ownedBanners = profile["banners"]
    ownedBanners.sort()


    if set(bannernames).intersection(set(ownedBanners)) == set(bannernames):
        return False

    newbanner = choice(bannernames)
    while newbanner in ownedBanners:
        newbanner = choice(bannernames)
    
    addBanner(profile["userid"], newbanner)
    return newbanner


def levelCheck(level):
    async def predicate(ctx):
        profile = getUserValues(ctx.author.id)
        print(profile["level"])
        return profile["level"] >= level
    return commands.check(predicate)


def isServerBooster():
    async def predicate(ctx):
        noricCommunity = ctx.guild
        boosters = noricCommunity.premium_subscribers
        return ctx.author in boosters or checkRole(ctx.author, "Clown")
    return commands.check(predicate)

def fetchDate(user):
    profile = getUserValues(user)

    date = profile["lastMatch"]
    
    dateObject = datetime.datetime.strptime(date, "%Y/%m/%d").date()
    return dateObject

def checkRecentPugActivity(user):
    date = fetchDate(user)

    currentDate = datetime.datetime.now()
    splitting = currentDate.strftime("%Y/%m/%d")
    currentDate = datetime.datetime.strptime(splitting, "%Y/%m/%d").date()

    delta = currentDate - date
    
    return delta.days

def updatePugActivity(user):
    currentDate = datetime.datetime.now()
    splitting = currentDate.strftime("%Y/%m/%d")
    currentDate = datetime.datetime.strptime(splitting, "%Y/%m/%d").date()



    replaceUserValue(user, "lastMatch", str(currentDate).replace("-", "/"))


def updateHangmanActivity(user, crystalamount):
    with open("hangmancd.json", "r") as fa:
        data = json.load(fa)
    
    profile = None
    for users in data:
        if users["dcid"] == user:
            profile = users
            date = users["time"]
            break
    
    currentDate = datetime.datetime.today()
    splitting = currentDate.strftime("%Y/%m/%d")

    newProfile = {
        "dcid": user,
        "uses": 1,
        "time": splitting
    }

    if profile == None:
        data.append(newProfile)
        with open("hangmancd.json", "w") as fs:
            json.dump(data, fs, indent=5)
        return


    dateObject = datetime.datetime.strptime(date, "%Y/%m/%d").date()
    currentDate = datetime.datetime.strftime(currentDate, "%Y/%m/%d")
    currentDate = datetime.datetime.strptime(currentDate, "%Y/%m/%d").date()
    print(dateObject, currentDate)
    delta = currentDate - dateObject
    print(delta.days)

    if delta.days > 0:
        profile["time"] = splitting
        profile["uses"] = 1
    elif crystalamount != 0:
        profile["uses"] += 1


    with open("hangmancd.json", "w") as fs:
        json.dump(data, fs, indent=5)



def getHangmanProfile(user):
    with open("hangmancd.json", "r") as fa:
        data = json.load(fa)
    
    for profile in data:
        if profile["dcid"] == user:
            return profile

def overwriteBanner(profileid, link):
    with open("userdata.json", "r") as fa:
        data = json.load(fa)
    
    for profile in data:
        if profile["userid"] == profileid:
            profile["equippedBanner"] = link
            break
    
    with open("userdata.json", "w") as fs:
        json.dump(data, fs, indent=5)

def removeLevel(profile, amount):
    with open("userdata.json", "r") as fa:
        data = json.load(fa)
    
    for profiles in data:
        if profiles["userid"] == profile:
            profiles["level"] -= amount
            break
    
    with open("userdata.json", "w") as fs:
        json.dump(data, fs, indent=5)


async def rematch(player1, player2, channel, bot, function):

    async def channelRemover():
        x = 10
        while x > 0:
            await asyncio.sleep(1)
            x -= 1
        
        await stopGame(channel)

    message = "React for a rematch"

    msg = await channel.send(message)
    await msg.add_reaction("🟢")
    await msg.add_reaction("🔴")

    validReactions = ["🔴", "🟢"]

    reactions = []
    players = [player1, player2]

    while len(players) > 0 and "🔴" not in reactions:
        try:
            def check(reaction, user):
                return reaction.message.id == msg.id and user in players and str(reaction.emoji) in validReactions

            reaction, user = await bot.wait_for("reaction_add", check=check, timeout=25.0)
            players.remove(user)
            reactions.append(str(reaction))

            if str(reaction) == "🟢":
                message += f"\n✅ {user.name}"
                await msg.edit(content=message)

            else:
                await msg.edit(content=f"{user.mention} did not agree to a rematch.")
                await stopGame(channel)
                return
        except asyncio.TimeoutError:
            await msg.edit(content="**EXPIRED**")
            await stopGame(channel)
            return

    if "🔴" not in reactions:
        bot.loop.create_task(channelRemover())
        await function

def createScore(player1: discord.Member, player2: discord.Member):
    with open("scores.json", "r") as fs:
        data = json.load(fs)
    
    profile = {
        "players": [player1.id, player2.id],
        "name1": player1.name,  
        "name2": player2.name,
        str(player1.id): 0,
        str(player2.id): 0
    }

    data.append(profile)

    with open("scores.json", "w") as fa:
        json.dump(data, fa, indent=5)


def bjScoreManager(player1: discord.Member, player2: discord.Member, winner):

    with open("scores.json", "r") as fs:
        data = json.load(fs)
    
    existingProfile = False

    wantedInformation = None



    for profile in data:
        if player1.id in profile["players"] and player2.id in profile["players"]:
            profile[str(winner)] += 1
            existingProfile = True
            wantedInformation = profile
            break
    
    print(existingProfile)

    if not existingProfile:
        createScore(player1, player2)
        bjScoreManager(player1, player2, winner)
        with open("scores.json", "r") as fa:
            data = json.load(fa)


    with open("scores.json", "w") as fa:
        json.dump(data, fa, indent=5)
    return wantedInformation

class idManager():
    def __init__(self, id):
        self.id = id
    

    def add(self, amount):
        addCrystals(self.id, amount)
        return amount
    def remove(self, amount):
        subtractCrystals(self, amount)
    def fetchProfile(self):
        return getUserValues(self.id)
    def addInventoryItem(self, item, amount):
        addInventoryItem(self.id, item, amount)
        return amount


async def helpMessage(chat: discord.TextChannel, user: discord.Member):
    
    pvp_gamemodes = f"""✂️ **Rock Paper Scissors** ✂️
▫️ I dont think we have to explain much
▫️ `Command:` !phil rps `user` `amount` 
▫️ **Example**: !phil rps @Noric 400
\n🃏 **Black Jack** 🃏
▫️ Explaination: https://discord.com/channels/919963255005401118/964122363992109116/1056283444193263627
▫️ `Command:` !phil blackjack `user` `amount`
▫️ **Example**: !phil blackjack @Noric 400
\n🎲 **Dice** 🎲
▫️ You and the challenged opponent roll a dice. The one with the bigger number wins
▫️ `Command:` !phil dice `user` `amount`
▫️ **Example**: !phil dice @Noric 400
\n🔴 **Connect-Four** 🟡
▫️ I dont think we have to explain much
▫️ `Command` !phil connect4
▫️ **Example**: !phil rps @Noric 400
\n🎉 **Party** 🎉
▫️ A mixture of many different gamemodes such as **Higher Lower**, **Guess the number**, **Deadly Button** etc
▫️ Each gamemode will briefly be explained on the start of the round
▫️ The loser of the round will be excluded from the game
▫️ Last one standing wins the entire crystal pool
▫️ Joining a game requires atleast 400 crystals
▫️ `Command:` !phil party
\nHope you are able to apply the given information {user.mention}"""

    general_message = f"""
👪 **The Team** 👪
▫️ **Noric** - Owner of pugs
▫️ **Avalon** - Developer of Philer
▫️ **Shuri** - Server Manager
▫️ **ADMINMANDEM** - present (Dont tag mr Mandem)
▫️ **Niewo** - present (Dont tag him)
If you have any questions about a topic, please ask the according person
\n
🤼‍♂️ **Pugs** 🤼‍♂️
`What are Pugs?`
Pugs is basically a custom 5v5. It's providing balanced and fun matches.
**2** captains are being picked, who can create their team using the participating players.
In order to become a captain you **must** own the captain role that can be acquired by asking for it in the corresponding channel.
**NOTE:** The captain role will only be given to people who are really good at the game.
Currently, there are **only** High Diamond - Grandmaster lobbies. Your skill must fit to the lobbies in order to get picked actively.
We do **not** guarantee that you can play a lot of games. It depends on the players.
\nMake sure to select the **Pugs** category below to find out more about them
\n Hope you are able to apply the given information {user.mention}"""

    gambling_message = f"""🎰 **Slots** 🎰
▫️ I dont think we have to explain how it works.
▫️ All symbols equal (🍒 | 🍒 | 🍒) ≙ **2000** Crystals 
▫️ First and Second symbol equal (🍒 | 🍒 | 🍋) ≙ **400** Crystals.
▫️`Command:` !phil slots
\n 🔴 **Roulette** ⚫ 
▫️ I dont think we have to explain how it works.
▫️ The principle remains the same. We cut down the numbers to 1 - 10.
▫️ We can't apply the exact Roulette rules because x36 multiplier would be ridicilous in our system
▫️ Even Numbers ≙ ⚫ x2 Multiplier
▫️ Odd Numbers ≙ 🔴 x2 Multiplier
▫️ Hitting a Number ≙ 🟢 x4 Multiplier
▫️ `Command:` !phil roulette `color or number` `amount`
\n 🟡 **Coinflip** 🟡
▫️ I dont think we have to explain how it works.
▫️ `Command:` !phil coinflip `amount`
\nHope you are able to apply the given information {user.mention}"""


    selections = []

    messageDict = {
        "General": "About the team, pugs etc.",
        "Pugs": "How to participate, how they work etc.",
        "Gambling": "Everything about becomming rich or broke.",
        "PVP Gamemodes": "Everyting about scamming your friends.",
        "Payout": "How to receive the crystals."
    }


    informationDict = {
        "General": general_message,
        "Pugs": "You participate",
        "Gambling": gambling_message,
        "PVP Gamemodes": pvp_gamemodes,
        "Payout": "lol"
    }


    for key, value in messageDict.items():
        selections.append(discord.SelectOption(label=key, description=value, value=key))
    

    async def callback(interaction: discord.Interaction):
        description = select.values[0]
        message = informationDict[description]

        await interaction.message.edit(content=message)
        await interaction.response.defer()


    select = discord.ui.Select(options=[x for x in selections])
    select.callback = callback

    view = discord.ui.View()
    view.add_item(select)

    await chat.send("Please select an option", view=view)


class Gamemode(ABC):
    def __init__(self, name: str, crystals: int, ctx, bot, *players: discord.Member):
        self.name = name
        self.crystals = crystals
        self.players = players
        self.ctx = ctx
        self.bot = bot
        self.channel = None
        self.participants = None
    
    @abstractmethod
    async def gamemode(self):
        pass

    @abstractmethod
    async def joinMethod(self):
        pass

    async def createChannel(self):
        guild = self.ctx.message.guild
        category = discord.utils.get(self.ctx.guild.categories, name="GAME MODES")
        overwrites = {
                guild.default_role: discord.PermissionOverwrite(send_messages=False),
                self.bot.user: discord.PermissionOverwrite(send_messages=True)
            }
        for player in self.players:
            overwrites[player] = discord.PermissionOverwrite(send_messages=True)


        channel = await guild.create_text_channel(f"╠-{self.name}-room-{randrange(1, 101)}", category=category, overwrites=overwrites)

        self.channel = channel

    async def sendpvpRequest(self):
        author = self.players[0]
        opponent = self.players[1]
        
        authorCanGamble = ableToGamble(author)
        opponentCanGamble = ableToGamble(opponent)

        if authorCanGamble != True and opponentCanGamble != True:
            return False
        
        yes = '✔️'
        no = '❌'

        validReactions = ['❌',  '✔️']

        message = await self.ctx.reply(f"Challenged **{opponent.name}** to {self.name}. Waiting for him/her to accept the match.")
        await message.add_reaction(yes)
        await message.add_reaction(no)
        try:
            def check(reaction, user):
                return user == opponent and str(reaction.emoji) in validReactions

            reaction, user = await self.bot.wait_for('reaction_add', timeout=60.0, check=check)

        except asyncio.TimeoutError:
            await self.ctx.reply(f"{self.name} offer expired.")
            return False
        
        if str(reaction.emoji) == yes:
            await self.createChannel()
            return True
        else:
            return False

    async def sendJoinRequest(self, minPlayers, maxPlayers):
        viewUI = discord.ui.View()
        joinButton = discord.ui.Button(style=discord.ButtonStyle.green, label=f"Join ({self.crystals} Crystals)")
        viewUI.add_item(joinButton)

        guild = self.ctx.message.guild
        category = discord.utils.get(self.ctx.guild.categories, name="GAME MODES")
        overwrites = {
                guild.default_role: discord.PermissionOverwrite(send_messages=False),
                self.ctx.author: discord.PermissionOverwrite(send_messages=True),
                self.bot.user: discord.PermissionOverwrite(send_messages=True)
            }

        participants = [self.ctx.author]


        def starterEmbed(playerlist):

            playermentions = ''
            for profile in playerlist:
                playermentions += profile.mention + "\n"

            embed = discord.Embed(color=discord.Color.green(), title=f"{self.name} Lobby")
            try:
                embed.add_field(name="Players", value=f"{playermentions}", inline=False)
            except:
                embed.add_field(name="Players", value=f"{playermentions}", inline=False)
            embed.add_field(name="Count", value=f"{len(playerlist)}/5")
            embed.add_field(name="Requires", value=f"≥{minPlayers}")
            embed.set_footer(text=f"Requested by {self.ctx.author.name}", icon_url=f"{self.ctx.author.avatar}")

            return embed


        async def joinButtonCallback(interaction: discord.Interaction):
            profile = getUserValues(interaction.user.id)
            if profile["crystals"] < self.crystals:
                await interaction.response.send_message("You dont have enough crystals.", ephemeral=True)
                return
            elif interaction.user in participants:
                await interaction.response.send_message("You are already participating.", ephemeral=True)
                return
            else:
                participants.append(interaction.user)
                await interaction.response.send_message("Successfully joined the game.", ephemeral=True)
                overwrites[interaction.user] = discord.PermissionOverwrite(send_messages=True)
                joinEmbed = starterEmbed(participants)
                await joinInterface.edit(view=viewUI, embed=joinEmbed)

        self.channel = await guild.create_text_channel(f"╠-{self.name}-{randrange(1,101)}", category=category, overwrites=overwrites)
        await self.ctx.send(f"Created a new channel {self.channel.mention}")
        joinEmbed = starterEmbed(participants)
        joinButton.callback = joinButtonCallback
        joinInterface = await self.channel.send(embed=joinEmbed, view=viewUI)

        async def startTimer():
            counter = 60
            while counter > 0 and len(participants) < maxPlayers:
                await asyncio.sleep(1)
                counter -= 1
            await joinInterface.delete()
            canStart = True
            print(canStart)
            return canStart
        
        task = self.bot.loop.create_task(startTimer())
        if not task.done():
            await task
        value = task.result()

        self.participants = participants
        await self.channel.edit(overwrites=overwrites)
        print(self.channel)
        return value

    async def start(self):
        response = await self.joinMethod()
        print(response)
        if response:
            await self.gamemode()
    
    async def rematch(self):
        content = "React for a rematch. The crystal amount will be the same."
        msg = await self.channel.send(content)
        yes = '✔️'
        no = '❌'
        await msg.add_reaction(yes)
        await msg.add_reaction(no)

        validReactions = ['❌',  '✔️']
        alreadyReacted = []

        if self.participants != None:
            self.players = self.participants

        while len(alreadyReacted) < len(self.players):
            try:
                def check(reaction, user):
                    return user in self.players and str(reaction) in validReactions and reaction.message.id == msg.id and user not in alreadyReacted
                reaction, user = await self.bot.wait_for("reaction_add", check=check, timeout=60.0)
                if str(reaction) == '❌':
                    await msg.edit(content=f"{user.mention} did not agree to a rematch.")
                    await stopGame(self.channel)
                    return
                else:
                    alreadyReacted.append(user)
                    content += f"\n✅ {user.name}"
                    await msg.edit(content=content)
            except asyncio.TimeoutError:
                await msg.edit(content="**EXPIRED**")
                await stopGame(self.channel)
                return

        await self.gamemode()        



