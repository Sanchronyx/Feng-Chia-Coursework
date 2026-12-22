import youtube_dl
from discord.ext import commands

class MusicPlayer:
    def __init__(self) -> None:
        self.__queue = [] # Music queue
        self.__isPlaying:bool = False
    
    async def play(self, ctx, song):
        print("Play song")


