# -*- coding: utf-8 -*-
import sys
import discord
import requests
import os
from dotenv import load_dotenv

# Windows 終端機 UTF-8 輸出（避免中文亂碼）
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

# 載入 .env 檔案中的環境變數（請先複製 .env.example 為 .env 並填入值）
load_dotenv()

DISCORD_TOKEN  = os.environ["DISCORD_TOKEN"]       # Discord Bot Token
N8N_WEBHOOK_URL = os.environ["N8N_WEBHOOK_URL"]    # n8n Webhook URL
CHANNEL_ID      = int(os.environ["CHANNEL_ID"])    # 監聽的 Discord 頻道 ID

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f"Bot 已上線：{client.user}")

@client.event
async def on_message(message):
    if message.author.bot:
        return
    if message.channel.id != CHANNEL_ID:
        return

    payload = {
        "content": message.content,
        "author": str(message.author),
        "author_id": str(message.author.id),
        "channel": str(message.channel.name)
    }

    try:
        response = requests.post(N8N_WEBHOOK_URL, json=payload, timeout=15)
        await message.add_reaction("\u2705")
    except Exception as e:
        print(f"轉發失敗：{e}")
        await message.add_reaction("\u274c")

client.run(DISCORD_TOKEN)
