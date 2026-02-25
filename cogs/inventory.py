import discord
from discord.ext import commands
from discord import app_commands
from philerfunctions import *

class inventory(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_ready(self):
        print("Loaded inventory command")
    

    @commands.command(aliases=["inventory"])
    async def inv(self, ctx):
        try:
            authorid = int(pingToID(ctx.message.content.split(' ') [2]))
            msgAuthor = self.bot.get_user(authorid)
        except:
            authorid = ctx.author.id
            msgAuthor = ctx.author

        profile = getUserValues(authorid)

        if profile is None:
            await ctx.reply("User doen't have a profile.")
            return
        
        displayname = profile["discordname"]
        inventory = profile["inventory"]

        freespins = inventory["freespins"]
        lootboxes = inventory["lootboxes"]
        freeRouletteGames = inventory["rouletteGames"]
        rewards = inventory["rewards"]
        guessGames = inventory["guessGames"]

        embed = discord.Embed(title=f"{displayname}'s inventory", color=discord.Colour.blue())
        if msgAuthor.avatar == None:
            embed.set_thumbnail(url='https://media.tenor.com/w-wgMQ6BCvsAAAAC/npc-epic.gif')
        else:
            embed.set_thumbnail(url=f"{msgAuthor.avatar}")
        embed.set_image(url='https://media.discordapp.net/attachments/797174465905557556/1059104703394365539/philer.gif')
        embed.add_field(name='💼 Lootboxes', value=f"{lootboxes}", inline=True)
        embed.add_field(name='🎰 Free Spins', value=f"{freespins}", inline=True)
        embed.add_field(name='🧧 Roulette Tickets', value=f"{freeRouletteGames}", inline=False)
        embed.add_field(name='💰 Rewards', value=f"{rewards}", inline=True)
        embed.add_field(name='🎲 Guess Games', value=f"{guessGames}")

        await ctx.reply(embed=embed)


    @app_commands.command(name="inventory", description="Displays an inventory of your choice.")
    async def inventory(self, interaction: discord.Interaction, user: str = None):

        if user == None:
            authorid = interaction.user.id
            msgAuthor = interaction.user
        else:
            profile = int(pingToID(user))
            fetchedProfile = self.bot.get_user(profile)
            authorid = fetchedProfile.id
            msgAuthor = fetchedProfile

        profile = getUserValues(authorid)

        if profile is None:
            await interaction.response.send_message("User doen't have a profile.")
            return
        
        displayname = profile["discordname"]
        inventory = profile["inventory"]

        freespins = inventory["freespins"]
        lootboxes = inventory["lootboxes"]
        freeRouletteGames = inventory["rouletteGames"]
        rewards = inventory["rewards"]
        guessGames = inventory["guessGames"]

        embed = discord.Embed(title=f"{displayname}'s inventory", color=discord.Colour.blue())
        if msgAuthor.avatar == None:
            embed.set_thumbnail(url='https://media.tenor.com/w-wgMQ6BCvsAAAAC/npc-epic.gif')
        else:
            embed.set_thumbnail(url=f"{msgAuthor.avatar}")
        embed.set_image(url='https://media.discordapp.net/attachments/797174465905557556/1059104703394365539/philer.gif')
        embed.add_field(name='💼 Lootboxes', value=f"{lootboxes}", inline=True)
        embed.add_field(name='🎰 Free Spins', value=f"{freespins}", inline=True)
        embed.add_field(name='🧧 Roulette Tickets', value=f"{freeRouletteGames}", inline=False)
        embed.add_field(name='💰 Rewards', value=f"{rewards}", inline=True)
        embed.add_field(name='🎲 Guess Games', value=f"{guessGames}")

        await interaction.response.send_message(embed=embed)


async def setup(bot):
    await bot.add_cog(inventory(bot))