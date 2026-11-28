import os
import random
import asyncio
import datetime
import aiohttp
import discord
from discord.ext import commands, tasks
from zoneinfo import ZoneInfo
from duckduckgo_search import DDGS

# --- KONFIGURASI ---
WITA = ZoneInfo("Asia/Makassar")
WAKTU_KIRIM = datetime.time(hour=7, minute=0, tzinfo=WITA)  # Kirim otomatis jam 07:00 pagi
CHANNEL_ID = 1574452641357111399  # <--- GANTI DENGAN CHANNEL ID KAMU

KATA_KUNCI_PAGI = [
    "site:pinterest.com ucapan selamat pagi bapak bapak",
    "site:pinterest.com gambar selamat pagi bunga kopi",
    "site:pinterest.com meme selamat pagi lucu indonesia",
    "site:pinterest.com kata kata selamat pagi penuh berkah",
    "site:pinterest.com stiker selamat pagi wa lucu",
    "site:pinterest.com selamat pagi saudara sahabatku"
]

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)
riwayat_url = []

def cari_gambar_sync():
    query = random.choice(KATA_KUNCI_PAGI)
    try:
        with DDGS() as ddgs:
            hasil = list(ddgs.images(query, max_results=30))
            kandidat = [
                item["image"] for item in hasil
                if "i.pinimg.com" in item.get("image", "")
                and item["image"] not in riwayat_url
            ]
            if kandidat:
                terpilih = random.choice(kandidat)
                riwayat_url.append(terpilih)
                if len(riwayat_url) > 30:
                    riwayat_url.pop(0)
                return terpilih
    except Exception as e:
        print(f"[Error Pinterest]: {e}")
    return None

async def cek_link_aktif(url: str) -> bool:
    try:
        async with aiohttp.ClientSession() as session:
            async with session.head(url, timeout=5) as resp:
                return resp.status == 200
    except Exception:
        return False

async def ambil_meme_valid():
    for _ in range(3):
        url = await asyncio.to_thread(cari_gambar_sync)
        if url and await cek_link_aktif(url):
            return url
    return None

@tasks.loop(time=WAKTU_KIRIM)
async def kirim_meme_pagi():
    channel = bot.get_channel(CHANNEL_ID)
    if channel:
        url = await ambil_meme_valid()
        if url:
            await channel.send(url)

@bot.event
async def on_ready():
    print(f"Bot {bot.user} online!")
    if not kirim_meme_pagi.is_running():
        kirim_meme_pagi.start()

@bot.command(name="pagi")
async def tes_pagi(ctx):
    async with ctx.typing():
        url = await ambil_meme_valid()
        if url:
            await ctx.send(url)
        else:
            await ctx.send("Gagal mengambil gambar dari Pinterest, coba ketik `!pagi` lagi!")

bot.run(os.environ["DISCORD_TOKEN"])
