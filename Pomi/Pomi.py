import discord
from discord.ext import commands
import os
import asyncio
from cogs.Timer import PomiTimer


intents = discord.Intents.default()
intents.message_content = True 
version = 'BASIC'
pomi_version = discord.Game(f"Pomodoro Bot {version}")
Pomi = commands.Bot(command_prefix = "!", activity=pomi_version, help_command=None, intents=intents)

@Pomi.event
async def on_ready():
    print("*********************")
    print("Let's start studying!")
    print("*********************")

async def setup():
    await Pomi.add_cog(PomiTimer(Pomi))

if __name__ == "__main__":
    asyncio.run(setup())
    Pomi.run(os.environ["DISCORD_TOKEN"])