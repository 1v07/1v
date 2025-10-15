import discord
from discord.ext import commands
import yt_dlp
import asyncio

# --- Bot Configuration ---
BOT_TOKEN = "YOUR_BOT_TOKEN"

# --- Bot Setup ---
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

# --- FFMPEG Options ---
FFMPEG_OPTIONS = {
    'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
    'options': '-vn',
}

# --- YTDL Options ---
YTDL_FORMAT_OPTIONS = {
    'format': 'bestaudio/best',
    'outtmpl': '%(extractor)s-%(id)s-%(title)s.%(ext)s',
    'restrictfilenames': True,
    'noplaylist': True,
    'nocheckcertificate': True,
    'ignoreerrors': False,
    'logtostderr': False,
    'quiet': True,
    'no_warnings': True,
    'default_search': 'auto',
    'source_address': '0.0.0.0'
}

ytdl = yt_dlp.YoutubeDL(YTDL_FORMAT_OPTIONS)

class Music(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.song_queue = {}

    def play_next_song(self, ctx):
        if self.song_queue[ctx.guild.id]:
            song = self.song_queue[ctx.guild.id].pop(0)
            source = discord.FFmpegPCMAudio(song['url'], **FFMPEG_OPTIONS)
            ctx.voice_client.play(source, after=lambda _: self.play_next_song(ctx))
            asyncio.run_coroutine_threadsafe(ctx.send(f"Now playing: {song['title']}"), self.bot.loop)

    @commands.command()
    async def join(self, ctx):
        if ctx.author.voice is None:
            await ctx.send("You are not in a voice channel!")
            return
        channel = ctx.author.voice.channel
        if ctx.voice_client is None:
            await channel.connect()
        else:
            await ctx.voice_client.move_to(channel)

    @commands.command()
    async def leave(self, ctx):
        if ctx.voice_client is not None:
            self.song_queue[ctx.guild.id] = []
            await ctx.voice_client.disconnect()
        else:
            await ctx.send("I am not in a voice channel!")

    @commands.command()
    async def play(self, ctx, *, search: str):
        if ctx.author.voice is None:
            await ctx.send("You are not in a voice channel!")
            return

        if ctx.voice_client is None:
            await ctx.invoke(self.join)

        loop = self.bot.loop or asyncio.get_event_loop()
        data = await loop.run_in_executor(None, lambda: ytdl.extract_info(f"ytsearch:{search}", download=False))

        if 'entries' in data:
            data = data['entries'][0]

        song = {
            'url': data['url'],
            'title': data['title'],
        }

        if ctx.guild.id not in self.song_queue:
            self.song_queue[ctx.guild.id] = []

        if ctx.voice_client.is_playing() or ctx.voice_client.is_paused():
            self.song_queue[ctx.guild.id].append(song)
            await ctx.send(f"Added to queue: {song['title']}")
        else:
            source = discord.FFmpegPCMAudio(song['url'], **FFMPEG_OPTIONS)
            ctx.voice_client.play(source, after=lambda _: self.play_next_song(ctx))
            await ctx.send(f"Now playing: {song['title']}")

    @commands.command()
    async def pause(self, ctx):
        if ctx.voice_client.is_playing():
            ctx.voice_client.pause()
            await ctx.send("Paused the music.")
        else:
            await ctx.send("No music is playing.")

    @commands.command()
    async def resume(self, ctx):
        if ctx.voice_client.is_paused():
            ctx.voice_client.resume()
            await ctx.send("Resumed the music.")
        else:
            await ctx.send("The music is not paused.")

    @commands.command()
    async def skip(self, ctx):
        if ctx.voice_client.is_playing():
            ctx.voice_client.stop()
            await ctx.send("Skipped the current song.")
        else:
            await ctx.send("No music is playing.")

    @commands.command()
    async def queue(self, ctx):
        if ctx.guild.id not in self.song_queue or not self.song_queue[ctx.guild.id]:
            await ctx.send("The queue is empty.")
            return

        embed = discord.Embed(title="Song Queue", color=discord.Color.blue())
        for i, song in enumerate(self.song_queue[ctx.guild.id]):
            embed.add_field(name=f"{i+1}. {song['title']}", value="\u200b", inline=False)
        await ctx.send(embed=embed)

# --- Events ---
@bot.event
async def on_ready():
    print(f'Logged in as {bot.user.name} ({bot.user.id})')
    await bot.add_cog(Music(bot))
    print('------')

# --- Run the Bot ---
if __name__ == "__main__":
    if BOT_TOKEN == "YOUR_BOT_TOKEN":
        print("Please replace 'YOUR_BOT_TOKEN' with your actual bot token in the bot.py file.")
    else:
        bot.run(BOT_TOKEN)