import discord
from discord.ext import commands
import os
import json
import random
from datetime import date

# 設定
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents) # 確実に動くよう「!」に変えたよ

DATA_FILE = 'points.json'

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

@bot.event
async def on_ready():
    print(f'{bot.user} 起動完了')

@bot.command(name='礼拝')
async def worship(ctx):
    data = load_data()
    user_id = str(ctx.author.id)
    today = str(date.today())
    if user_id not in data:
        data[user_id] = {'points': 0, 'last_worship': ''}
    if data[user_id]['last_worship'] == today:
        await ctx.send(f'{ctx.author.mention}、本日の礼拝は既に済んでいます。')
        return
    pts = random.randint(10, 20)
    data[user_id]['points'] += pts
    data[user_id]['last_worship'] = today
    save_data(data)
    await ctx.send(f'姫様に礼拝した。{pts}ポイントを獲得（合計: {data[user_id]["points"]}pt）')

@bot.command(name='ポイント付与')
@commands.has_permissions(administrator=True)
async def give_pts(ctx, member: discord.Member, amount: int):
    data = load_data()
    u_id = str(member.id)
    if u_id not in data:
        data[u_id] = {'points': 0, 'last_worship': ''}
    data[u_id]['points'] += amount
    save_data(data)
    await ctx.send(f'{member.display_name}に{amount}pt付与しました。')

@bot.command(name='マイナスポイント')
@commands.has_permissions(administrator=True)
async def reduce_pts(ctx, member: discord.Member, amount: int):
    data = load_data()
    u_id = str(member.id)
    if u_id in data:
        data[u_id]['points'] -= amount
        save_data(data)
        await ctx.send(f'{member.display_name}から{amount}pt没収しました。')

@bot.command(name='ランク')
async def ranking(ctx):
    data = load_data()
    if not data:
        await ctx.send('まだ信者がいません。')
        return
    sorted_users = sorted(data.items(), key=lambda x: x[1]['points'], reverse=True)
    res = "【姫教 信心深さランキング】\n"
    emojis = {0: "🥇", 1: "🥈", 2: "🥉"}
    for i, (u_id, info) in enumerate(sorted_users[:10]):
        user = bot.get_user(int(u_id))
        name = user.display_name if user else f"不明({u_id})"
        rank_label = emojis.get(i, f"{i+1}位")
        res += f"{rank_label}: {name} - {info['points']}pt\n"
    await ctx.send(res)

token = os.getenv('DISCORD_TOKEN')
bot.run(token)
