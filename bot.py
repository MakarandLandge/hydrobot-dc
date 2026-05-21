import discord
from discord.ext import commands, tasks
from discord import app_commands
import asyncio
import json
import os
from datetime import datetime

# ─── Config ───────────────────────────────────────────────────────────────────
from dotenv import load_dotenv
load_dotenv()
TOKEN = os.environ.get("DISCORD_TOKEN") # Set this in Replit Secrets
DATA_FILE = "data.json"

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# ─── Data Helpers ─────────────────────────────────────────────────────────────
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"personal": {}, "server": {}}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

# ─── Water Messages ───────────────────────────────────────────────────────────
WATER_MESSAGES = [
    "💧 Time to drink water! Stay hydrated, champion! 🏆",
    "🚰 Hey! Your body is 60% water — top it up! 💙",
    "💦 Water o'clock! Put down the coffee and grab some H₂O! ☕➡️💧",
    "🌊 Hydration check! Have you had water recently? Drink up! 😊",
    "💧 Your plants need water. So do you. Don't forget yourself! 🌱",
    "🥤 Sip sip hooray! Time for your water reminder! 🎉",
    "💙 Friendly reminder: Water = Energy. Drink some now! ⚡",
    "🌊 The ocean called — it says drink more water! 🐠",
]

import random
def get_water_message():
    return random.choice(WATER_MESSAGES)

# ─── Background Tasks ─────────────────────────────────────────────────────────
@tasks.loop(minutes=1)
async def reminder_loop():
    now = datetime.now()
    data = load_data()

    # Personal reminders
    for user_id, info in list(data["personal"].items()):
        interval = info.get("interval", 60)  # minutes
        last = info.get("last_sent", 0)
        if (now.timestamp() - last) >= interval * 60:
            try:
                user = await bot.fetch_user(int(user_id))
                await user.send(get_water_message())
                data["personal"][user_id]["last_sent"] = now.timestamp()
                save_data(data)
            except Exception:
                pass  # User may have DMs off

    # Server reminders
    for guild_id, info in list(data["server"].items()):
        interval = info.get("interval", 60)
        last = info.get("last_sent", 0)
        channel_id = info.get("channel_id")
        if (now.timestamp() - last) >= interval * 60:
            try:
                channel = bot.get_channel(int(channel_id))
                if channel:
                    await channel.send(get_water_message())
                    data["server"][guild_id]["last_sent"] = now.timestamp()
                    save_data(data)
            except Exception:
                pass

# ─── Bot Ready ────────────────────────────────────────────────────────────────
@bot.event
async def on_ready():
    print(f"✅ {bot.user} is online!")
    try:
        synced = await bot.tree.sync()
        print(f"✅ Synced {len(synced)} slash commands.")
    except Exception as e:
        print(f"❌ Sync error: {e}")
    reminder_loop.start()

# ─── Slash Commands ───────────────────────────────────────────────────────────

# /water start — personal DM reminders
@bot.tree.command(name="water_start", description="Start personal water reminders via DM")
@app_commands.describe(interval="Reminder interval in minutes (default: 60)")
async def water_start(interaction: discord.Interaction, interval: int = 60):
    if interval < 5:
        await interaction.response.send_message("⚠️ Minimum interval is 5 minutes.", ephemeral=True)
        return

    data = load_data()
    user_id = str(interaction.user.id)
    data["personal"][user_id] = {
        "interval": interval,
        "last_sent": datetime.now().timestamp()
    }
    save_data(data)

    await interaction.response.send_message(
        f"✅ Personal water reminders started! I'll DM you every **{interval} minutes**. 💧\n"
        f"Make sure your DMs are open!",
        ephemeral=True
    )

# /water stop — stop personal reminders
@bot.tree.command(name="water_stop", description="Stop your personal water reminders")
async def water_stop(interaction: discord.Interaction):
    data = load_data()
    user_id = str(interaction.user.id)

    if user_id in data["personal"]:
        del data["personal"][user_id]
        save_data(data)
        await interaction.response.send_message("🛑 Personal reminders stopped. Stay hydrated anyway! 💙", ephemeral=True)
    else:
        await interaction.response.send_message("ℹ️ You don't have any active reminders.", ephemeral=True)

# /water channel — server-wide reminders
@bot.tree.command(name="water_channel", description="Set server-wide water reminders in this channel (Admin only)")
@app_commands.describe(interval="Reminder interval in minutes (default: 60)")
@app_commands.checks.has_permissions(administrator=True)
async def water_channel(interaction: discord.Interaction, interval: int = 60):
    if interval < 5:
        await interaction.response.send_message("⚠️ Minimum interval is 5 minutes.", ephemeral=True)
        return

    data = load_data()
    guild_id = str(interaction.guild.id)
    data["server"][guild_id] = {
        "channel_id": str(interaction.channel.id),
        "interval": interval,
        "last_sent": datetime.now().timestamp()
    }
    save_data(data)

    await interaction.response.send_message(
        f"✅ Server-wide water reminders set in <#{interaction.channel.id}> every **{interval} minutes**! 💧"
    )

# /water channel_stop — stop server reminders
@bot.tree.command(name="water_channel_stop", description="Stop server-wide water reminders (Admin only)")
@app_commands.checks.has_permissions(administrator=True)
async def water_channel_stop(interaction: discord.Interaction):
    data = load_data()
    guild_id = str(interaction.guild.id)

    if guild_id in data["server"]:
        del data["server"][guild_id]
        save_data(data)
        await interaction.response.send_message("🛑 Server reminders stopped!")
    else:
        await interaction.response.send_message("ℹ️ No active server reminders found.")

# /water status — check current settings
@bot.tree.command(name="water_status", description="Check your current reminder settings")
async def water_status(interaction: discord.Interaction):
    data = load_data()
    user_id = str(interaction.user.id)
    guild_id = str(interaction.guild.id) if interaction.guild else None

    lines = ["📊 **Water Reminder Status**\n"]

    # Personal
    if user_id in data["personal"]:
        interval = data["personal"][user_id]["interval"]
        lines.append(f"👤 **Personal:** Every {interval} mins via DM ✅")
    else:
        lines.append("👤 **Personal:** Not active ❌")

    # Server
    if guild_id and guild_id in data["server"]:
        info = data["server"][guild_id]
        lines.append(f"📢 **Server:** Every {info['interval']} mins in <#{info['channel_id']}> ✅")
    else:
        lines.append("📢 **Server:** Not active ❌")

    await interaction.response.send_message("\n".join(lines), ephemeral=True)

# /water now — drink water right now!
@bot.tree.command(name="water_now", description="Send an instant water reminder to yourself")
async def water_now(interaction: discord.Interaction):
    await interaction.response.send_message(get_water_message())

# ─── Error Handling ───────────────────────────────────────────────────────────
@water_channel.error
@water_channel_stop.error
async def admin_error(interaction: discord.Interaction, error):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message("❌ You need **Administrator** permission for this.", ephemeral=True)

# ─── Keep-alive web server (for Replit + UptimeRobot) ─────────────────────────
from flask import Flask
from threading import Thread

app = Flask(__name__)

@app.route("/")
def home():
    return "💧 Water Bot is alive!"

def run_flask():
    app.run(host="0.0.0.0", port=8080)

def keep_alive():
    t = Thread(target=run_flask)
    t.daemon = True
    t.start()

# ─── Run ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    keep_alive()
    bot.run(TOKEN)
