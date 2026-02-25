import discord
from discord.ext import commands
from philerfunctions import *
from discord import app_commands


def createProfileEmbed(userid, bot, banner):
    profile = getUserValues(userid)

    displayname = profile["discordname"]
    profileid = profile["userid"]
    playerid = profile["playerID"]
    totalearnings = profile["totalEarnings"]
    crystals = profile["crystals"]
    gambleEarnings = profile["gambleEarnings"]
    totalGambled = profile["totalGambled"]
    level = profile["level"]
    #banner = profile["equippedBanner"]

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



class banners(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    

    @app_commands.command(name="banners", description="Shows your collected banners")
    async def banners(self, interaction: discord.Interaction):
        author = interaction.user

        profile = getUserValues(author.id)

        if profile == None:
            await interaction.response.send_message(ephemeral=True, content="You dont have a profile yet.")
            return
        

        banners = profile["banners"]

        embed = discord.Embed(title="Your collected banners", color=discord.Color.blurple())

        for key in banners:
            embed.add_field(name=f"{key[0].upper() + key[1:]}", value="Owned")
        
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @commands.command()
    async def banner(self, ctx, *, bannername):

        profile = getUserValues(ctx.author.id)

        if profile == None:
            await ctx.reply("You dont have a profile yet.")
            return

        banners = profile["banners"]
        
        if str(bannername).lower() in banners:
            changeBanner(ctx.author.id, str(bannername).lower())
            await ctx.reply("Successfully changed your banner.")
        else:
            await ctx.reply("You dont own this banner.")
        

    @commands.command()
    async def addbanner(self, ctx):
        if not checkRole(ctx.author, "Clown"):
            await ctx.reply("You cant use that command.")
            return
        
        try:
            profile = ctx.message.content.split(' ') [2]
            profile = int(pingToID(profile))
            profile = self.bot.get_user(profile)

            banner = ctx.message.content.split(' ') [3]
        except:
            await ctx.reply("Something went wrong.")
            return
        
        payload = addBanner(profile.id, banner.lower())
        if payload:
            await ctx.reply(f"Sucessfully added the banner to {profile.name}")
        else:
            await ctx.reply("Failed to add the banner. Invalid banner name?")


    @app_commands.command(name="setbanner", description="sets a custom banner. Server Boosters only")
    @isServerBooster()
    async def setbanner(self, interaction: discord.Interaction, link: str):
        try:
            embed = createProfileEmbed(interaction.user.id, self.bot, link)

            if not link.endswith(('png', 'gif', 'jpg', 'jpeg', 'webp')):
                await interaction.response.send_message("Unsupported format. Does your link end with an image format?", ephemeral=True)
                return

        except:
            await interaction.response.send_message("Couldn't fetch the image", ephemeral=True)
            return
        
        viewUI = discord.ui.View()

        appendButton = discord.ui.Button(style=discord.ButtonStyle.green, label="Apply")

        async def appendButtonCallback(interaction: discord.Interaction):
            overwriteBanner(interaction.user.id, link)
            await interaction.response.send_message("Successfully changed your banner", ephemeral=True)

        appendButton.callback = appendButtonCallback
        viewUI.add_item(appendButton)

        await interaction.response.send_message("This is a preview of your profile", embed=embed, ephemeral=True, view=viewUI)

async def setup(bot):
    await bot.add_cog(banners(bot))