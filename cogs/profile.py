import discord
from discord import app_commands
from discord.ext import commands
from philerfunctions import *


def createLeaderboard(aspect):
    with open("userdata.json", "r") as fa:
        data = json.load(fa)
    
    sortedList = sorted(data, key=lambda x: x[aspect], reverse=True)

    embed = discord.Embed(title="Leaderboard", description=f"Filter: {aspect}", color=discord.Color.dark_gold())

    counter = 1
    for user in sortedList:
        embed.add_field(name=f'{counter}. {user["discordname"]}', value=f'{user[aspect]}')
        if counter == 10:
            break
        counter += 1

    return embed


def createProfileEmbed(userid, bot):
    profile = getUserValues(userid)

    displayname = profile["discordname"]
    profileid = profile["userid"]
    playerid = profile["playerID"]
    totalearnings = profile["totalEarnings"]
    crystals = profile["crystals"]
    gambleEarnings = profile["gambleEarnings"]
    totalGambled = profile["totalGambled"]
    level = profile["level"]
    banner = profile["equippedBanner"]

    if not banner.startswith('https://'):
        banner = getBanner(profileid)

    requestedProfile = bot.get_user(profileid)

    date = fetchDate(userid)

    embed = discord.Embed(title=f"{displayname}'s profile", colour=discord.Colour.random())
    if requestedProfile.avatar != None:
        embed.set_thumbnail(url=f"{requestedProfile.avatar}")
    else:
        embed.set_thumbnail(url="https://media.tenor.com/w-wgMQ6BCvsAAAAC/npc-epic.gif")
    embed.add_field(name=" 👱 Player ID", value=f"{playerid}", inline=False)
    embed.set_image(url=banner)
    embed.add_field(name="💎 Crystals", value=f"{crystals}", inline=True)
    embed.add_field(name="🏆 Total Earnings", value=f"{totalearnings}", inline=True)
    embed.add_field(name="📈 Crystals earned by Gambling", value=f"{gambleEarnings}", inline=False)
    embed.add_field(name="📉 Crystals spent on Gambling", value=f"{totalGambled}")
    embed.set_footer(text=f"Pugs Level: {level} | Last match Activity: {str(date)}", icon_url="https://cdn.discordapp.com/emojis/867108512743817226.webp")

    return embed


class profile(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    





    @commands.command()
    async def profile(self, ctx):
        try:
            authorid = pingToID(ctx.message.content.split(' ') [2])
        except:
            authorid = ctx.author.id

        profile = getUserValues(authorid)

        if profile is None:
            await ctx.reply("User doen't have a profile.")
            return
        

        """""
        displayname = profile["discordname"]
        profileid = profile["userid"]
        playerid = profile["playerID"]
        totalearnings = profile["totalEarnings"]
        crystals = profile["crystals"]
        gambleEarnings = profile["gambleEarnings"]
        totalGambled = profile["totalGambled"]
        level = profile["level"]
        banner = profile["equippedBanner"]

        banner = getBanner(profileid)

        requestedProfile = self.bot.get_user(profileid)

        date = fetchDate(authorid)

        embed = discord.Embed(title=f"{displayname}'s profile", colour=discord.Colour.random())
        if requestedProfile.avatar != None:
            embed.set_thumbnail(url=f"{requestedProfile.avatar}")
        else:
            embed.set_thumbnail(url="https://media.tenor.com/w-wgMQ6BCvsAAAAC/npc-epic.gif")
        embed.add_field(name=" 👱 Player ID", value=f"{playerid}", inline=False)
        embed.set_image(url=banner)
        embed.add_field(name="💎 Crystals", value=f"{crystals}", inline=True)
        embed.add_field(name="🏆 Total Earnings", value=f"{totalearnings}", inline=True)
        embed.add_field(name="📈 Crystals earned by Gambling", value=f"{gambleEarnings}", inline=False)
        embed.add_field(name="📉 Crystals spent on Gambling", value=f"{totalGambled}")
        embed.set_footer(text=f"Pugs Level: {level} | Last match Activity: {str(date)}", icon_url="https://cdn.discordapp.com/emojis/867108512743817226.webp")
        """

        embed = createProfileEmbed(authorid, self.bot)

        await ctx.reply(embed=embed)


    @app_commands.command(name="profile", description="Displays the profile information of your choice.")
    async def slash_profile(self, interaction: discord.Interaction, user: str = None):

        if user == None:
            author = interaction.user

        else:
            reqP = int(pingToID(user))
            author = self.bot.get_user(reqP)

        profile = getUserValues(author.id)

        if profile is None:
            await interaction.response.send_message("User doen't have a profile.")
            return
        

        
        embed = createProfileEmbed(author.id, self.bot)

        await interaction.response.send_message(embed=embed)


    @app_commands.command(name="leaderboard", description="Displays the top pugs players")
    async def slash_leaderboard(self, interaction: discord.Interaction):

        msgAuthor = interaction.user

        levelButton = discord.ui.Button(style=discord.ButtonStyle.primary, label="Level", custom_id="lvlButton")
        totalEarningsButton = discord.ui.Button(style=discord.ButtonStyle.red, label="Total Earnings", custom_id="teButton")
        gambleEarnings = discord.ui.Button(style=discord.ButtonStyle.success, label="Gamble Earnings", custom_id="gmblButton")
        totalGambled = discord.ui.Button(style=discord.ButtonStyle.gray, label="Total Gambled")

        async def levelButtonCallback(interaction):
            if interaction.user != msgAuthor:
                await interaction.response.send_message(content="You can't interact with the buttons.", ephemeral=True)
                return
            embed = createLeaderboard("level")
            await interaction.message.edit(embed=embed, view=viewUI)
            await interaction.response.defer()


        async def totalEarningsButtonCallback(interaction):
            if interaction.user != msgAuthor:
                await interaction.response.send_message(content="You can't interact with the buttons.", ephemeral=True)
                return
            embed = createLeaderboard("totalEarnings")
            await interaction.message.edit(embed=embed, view=viewUI)
            await interaction.response.defer()


        async def gambleEarningsButtonCallback(interaction):
            if interaction.user != msgAuthor:
                await interaction.response.send_message(content="You can't interact with the buttons.", ephemeral=True)
                return
            embed = createLeaderboard("gambleEarnings")
            await interaction.message.edit(embed=embed, view=viewUI)
            await interaction.response.defer()


        async def totalGambledButtonCallback(interaction: discord.Interaction):
            if interaction.user != msgAuthor:
                await interaction.response.send_message(content="You can't interact with the buttons.", ephemeral=True)
                return
            embed = createLeaderboard("totalGambled")
            await interaction.message.edit(embed=embed, view=viewUI)
            await interaction.response.defer()            

        viewUI = discord.ui.View()
        viewUI.add_item(levelButton)
        viewUI.add_item(totalEarningsButton)
        viewUI.add_item(gambleEarnings)
        viewUI.add_item(totalGambled)


        defaultEmbed = createLeaderboard("level")
        msg = await interaction.response.send_message(embed=defaultEmbed, view=viewUI)

        levelButton.callback = levelButtonCallback
        totalEarningsButton.callback = totalEarningsButtonCallback
        gambleEarnings.callback = gambleEarningsButtonCallback
        totalGambled.callback = totalGambledButtonCallback

async def setup(bot):
    await bot.add_cog(profile(bot))