import discord
from discord.ext import commands
import asyncio
import yt_dlp

# --- 1. BOT SETUP & INTENTS ---
intents = discord.Intents.default()
intents.message_content = True  # Required for prefix commands like !play
intents.guilds = True
intents.voice_states = True    # Required for voice features

bot = commands.Bot(command_prefix="~", intents=intents)

# Configuration settings for yt-dlp to stream audio efficiently
YTDL_OPTIONS = {
    'format': 'bestaudio/best',
    'noplaylist': True,
    'quiet': True,
    'default_search': 'ytsearch', # Allows you to type song names instead of full links
    'source_address': '0.0.0.0'
}

# Configuration settings for FFmpeg streaming
FFMPEG_OPTIONS = {
    'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
    'options': '-vn'
}

ytdl = yt_dlp.YoutubeDL(YTDL_OPTIONS)
ommand(name="play")
async def play(ctx, *, search: str):
    # 1. Check if the bot is in a voice channel. If not, join the user's channel.
    if not ctx.voice_client:
        if ctx.author.voice:
            await ctx.author.voice.channel.connect()
        else:
            await ctx.send("❌ You need to be in a voice channel first!")
            return

    # If the bot is busy playing something else
    if ctx.voice_client.is_playing():
        ctx.voice_client.stop()

    await ctx.send(f"🔍 Searching for `{search}`...")

    # 2. Extract audio streaming data from YouTube safely using asyncio
    loop = asyncio.get_event_loop()
    try:
        data = await loop.run_in_executor(None, lambda: ytdl.extract_info(f"ytsearch:{search}", download=False))
        if 'entries' in data and len(data['entries']) > 0:
            # Take the first search result entry
            track_info = data['entries'][0]
        else:
            track_info = data
    except Exception as e:
        await ctx.send("❌ Failed to search or parse stream data from YouTube.")
        print(f"Extraction Error: {e}")
        return

    stream_url = track_info['url']
    song_title = track_info['title']

    # 3. Stream the raw audio directly into your Discord channel using FFmpeg
    audio_source = discord.FFmpegPCMAudio(stream_url, **FFMPEG_OPTIONS)
    ctx.voice_client.play(audio_source)

    await ctx.send(f"🎶 Now playing: **{song_title}**")

@bot.command(name="stop")
async def stop(ctx):
    if ctx.voice_client and ctx.voice_client.is_playing():
        ctx.voice_client.stop()
        await ctx.send("🛑 Stopped music stream.")
    else:
        await ctx.send("❌ Nothing is currently playing.")

@bot.command(name="leave")
async def leave(ctx):
    if ctx.voice_client:
        await ctx.voice_client.disconnect()
        await ctx.send("👋 Disconnected.")
    else:
        await ctx.send("❌ I am not currently in a voice channel!")

# =======================================================
# 🔑 RUN THE BOT
# =======================================================
DISCORD_BOT_TOKEN = "DISCORD_BOT_TOKEN"

bot.run(DISCORD_BOT_TOKEN)
@bot.event
async def on_ready():
    print(f"✅ Phantox Music Bot is Online!")
    print(f"🤖 Logged in as: {bot.user.name}")

# =======================================================
# 🎵 MUSIC COMMANDS
# =======================================================

@bot.command(name="join")
async def join(ctx):
    if not ctx.author.voice:
        await ctx.send("❌ You need to be in a voice channel first!")
        return
    channel = ctx.author.voice.channel
    try:
        await channel.connect()
        await ctx.send(f"👋 Connected to **{channel.name}**!")
    except Exception as e:
        # This will print the raw Windows system error to your PyCharm console
        await ctx.send(f"❌ Connection Failed! Dev Error Log: `{e}`")
        print(f"CRITICAL VOICE ERROR: {e}")

@bot.command(name="play")
async def play(ctx, *, search: str):
    if not ctx.voice_client:
        if ctx.author.voice:
            await ctx.author.voice.channel.connect()
        else:
            await ctx.send("❌ You need to be in a voice channel first!")
            return

    if ctx.voice_client.is_playing():
        ctx.voice_client.stop()

    await ctx.send(f"🔍 Searching for `{search}`...")

    loop = asyncio.get_event_loop()
    try:
        data = await loop.run_in_executor(None, lambda: ytdl.extract_info(f"ytsearch:{search}", download=False))
        if 'entries' in data and len(data['entries']) > 0:
            track_info = data['entries'][0]
        else:
            track_info = data
    except Exception as e:
        await ctx.send("❌ Failed to search or parse stream data from YouTube.")
        print(f"Extraction Error: {e}")
        return

    stream_url = track_info['url']
    song_title = track_info['title']

    audio_source = discord.FFmpegPCMAudio(stream_url, **FFMPEG_OPTIONS)
    ctx.voice_client.play(audio_source)

    await ctx.send(f"🎶 Now playing: **{song_title}**")

@bot.command(name="stop")
async def stop(ctx):
    if ctx.voice_client and ctx.voice_client.is_playing():
        ctx.voice_client.stop()
        await ctx.send("🛑 Stopped music stream.")
    else:
        await ctx.send("❌ Nothing is currently playing.")

@bot.command(name="leave")
async def leave(ctx):
    if ctx.voice_client:
        await ctx.voice_client.disconnect()
        await ctx.send("👋 Disconnected.")
    else:
        await ctx.send("❌ I am not currently in a voice channel!")

# =======================================================
# 🔑 RUN THE BOT
# =======================================================
DISCORD_BOT_TOKEN = "DISCORD_BOT_TOKEN"

bot.run(DISCORD_BOT_TOKEN)
