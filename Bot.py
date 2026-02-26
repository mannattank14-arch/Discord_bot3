import discord
from discord.ext import commands, tasks
from flask import Flask
import threading
import subprocess
import asyncio

TOKEN = "YOUR_BOT_TOKEN_HERE"
PREFIX = "!"

intents = discord.Intents.all()
bot = commands.Bot(command_prefix=PREFIX, intents=intents)

# ==============================
# KEEP ALIVE WEB SERVER
# ==============================

app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is alive!"

def run_web():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = threading.Thread(target=run_web)
    t.start()

# ==============================
# BOT READY
# ==============================

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    anti_sleep.start()
    auto_git_pull.start()

# ==============================
# ANTI SLEEP TASK (Every 3 min)
# ==============================

@tasks.loop(minutes=3)
async def anti_sleep():
    print("Bot active - preventing sleep")

# ==============================
# AUTO GIT PULL (Every 5 min)
# ==============================

@tasks.loop(minutes=5)
async def auto_git_pull():
    try:
        subprocess.run(["git", "pull"])
        print("GitHub updated.")
    except:
        print("Git pull failed.")

# ==============================
# PING COMMAND
# ==============================

@bot.command()
async def ping(ctx):
    latency = round(bot.latency * 1000)
    await ctx.send(f"🏓 Pong! {latency}ms")

# ==============================
# RULES COMMAND
# ==============================

@bot.command()
async def rules(ctx):
    embed = discord.Embed(
        title="🍊 Blox Fruits Server Rules",
        color=discord.Color.orange()
    )

    embed.description = """
🟠 No account buying, selling, or trading.  
🟠 No account exchanging.  
🟠 No Roblox scams.  
🟠 No exploiting or hacking in Blox Fruits.  
🟠 No toxic behavior.  
🟠 No spamming.  
🟠 No NSFW content.  
🟠 Respect all members and staff.  
🟠 No fake giveaways.  
🟠 Follow Roblox Terms of Service.
    """

    embed.set_image(url="PASTE_YOUR_BIG_GIF_LINK_HERE")

    await ctx.send(embed=embed)

# ==============================
# KICK COMMAND (ADMIN ONLY)
# ==============================

@bot.command()
@commands.has_permissions(administrator=True)
async def kick(ctx, member: discord.Member, *, reason="No reason provided"):
    if member.top_role >= ctx.guild.me.top_role:
        return await ctx.send("❌ I cannot kick this member (higher role than me).")

    await member.kick(reason=reason)
    await ctx.send(f"✅ {member} has been kicked.\nReason: {reason}")

# ==============================
# BAN COMMAND (ADMIN ONLY + ROLE CHECK)
# ==============================

@bot.command()
@commands.has_permissions(administrator=True)
async def ban(ctx, member: discord.Member, *, reason="No reason provided"):
    if member.top_role >= ctx.guild.me.top_role:
        return await ctx.send("❌ I cannot ban this member (higher role than me).")

    await member.ban(reason=reason)
    await ctx.send(f"🔨 {member} has been banned.\nReason: {reason}")

# ==============================
# MUTE COMMAND (ADMIN ONLY)
# ==============================

@bot.command()
@commands.has_permissions(administrator=True)
async def mute(ctx, member: discord.Member):
    role = discord.utils.get(ctx.guild.roles, name="Muted")

    if not role:
        role = await ctx.guild.create_role(name="Muted")
        for channel in ctx.guild.channels:
            await channel.set_permissions(role, send_messages=False, speak=False)

    await member.add_roles(role)
    await ctx.send(f"🔇 {member} has been muted.")

# ==============================
# WARN COMMAND (ADMIN ONLY)
# ==============================

@bot.command()
@commands.has_permissions(administrator=True)
async def warn(ctx, member: discord.Member, *, reason="No reason provided"):
    await ctx.send(f"⚠ {member} has been warned.\nReason: {reason}")

# ==============================
# ERROR HANDLER
# ==============================

@kick.error
@ban.error
@mute.error
@warn.error
async def admin_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ Only Administrators can use this command.")

# ==============================
# START BOT
# ==============================

keep_alive()
bot.run(TOKEN)
