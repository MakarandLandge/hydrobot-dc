# 💧 Water Reminder Discord Bot — Setup Guide

## What This Bot Does
- `/water_start [interval]` — Sends YOU a DM reminder every X minutes
- `/water_stop` — Stops your personal reminders
- `/water_channel [interval]` — Posts reminders in a channel (Admin only)
- `/water_channel_stop` — Stops server reminders (Admin only)
- `/water_status` — Check your current settings
- `/water_now` — Get an instant reminder

---

## Step 1: Create Your Discord Bot

1. Go to https://discord.com/developers/applications
2. Click **"New Application"** → give it a name (e.g. "Water Reminder")
3. Go to **Bot** tab → Click **"Add Bot"**
4. Under **Token** → Click **"Reset Token"** → Copy it (save it somewhere safe!)
5. Scroll down → Enable these **Privileged Gateway Intents**:
   - ✅ Message Content Intent
6. Go to **OAuth2 → URL Generator**:
   - Scopes: ✅ `bot`, ✅ `applications.commands`
   - Bot Permissions: ✅ `Send Messages`, ✅ `Read Messages/View Channels`
7. Copy the generated URL → Open in browser → Add bot to your server

---

## Step 2: Set Up Replit

1. Go to https://replit.com and create a free account
2. Click **"Create Repl"** → Choose **Python** → Name it "WaterBot"
3. Upload these files:
   - `bot.py`
   - `requirements.txt`
4. Go to **Secrets** (🔒 icon in sidebar) → Add:
   - Key: `DISCORD_TOKEN`
   - Value: *(paste your bot token)*
5. Click **Run** ▶️

---

## Step 3: Keep It Alive with UptimeRobot (Free)

1. Go to https://uptimerobot.com → Create free account
2. Click **"Add New Monitor"**:
   - Monitor Type: **HTTP(s)**
   - Friendly Name: `Water Bot`
   - URL: *(paste your Replit project URL, e.g. https://waterbot.yourusername.repl.co)*
   - Monitoring Interval: **5 minutes**
3. Click **"Create Monitor"**

✅ UptimeRobot will ping your bot every 5 minutes — keeping Replit awake 24/7!

---

## Step 4: Use the Bot

In your Discord server, type `/` to see all water commands:

| Command | Description |
|---|---|
| `/water_start 60` | Personal DM every 60 mins |
| `/water_start 30` | Personal DM every 30 mins |
| `/water_channel 60` | Server reminder every 60 mins |
| `/water_now` | Instant reminder |
| `/water_status` | Check settings |
| `/water_stop` | Stop personal reminders |
| `/water_channel_stop` | Stop server reminders |

---

## Troubleshooting

- **Bot not responding to slash commands?** Wait 1-2 minutes after first run for commands to sync.
- **Not receiving DMs?** Make sure your Discord privacy settings allow DMs from server members.
- **Bot goes offline?** Check UptimeRobot is set up correctly and pinging the right URL.
- **Token error?** Double-check the `DISCORD_TOKEN` secret in Replit.
