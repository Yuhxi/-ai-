import os
import discord
from openai import AsyncOpenAI

intents = discord.Intents.default()
intents.message_content = True  # لازم تفعّله بعد من موقع المطورين
client = discord.Client(intents=intents)
ai = AsyncOpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.environ["GROQ_API_KEY"],
)

history = {}  # آخر الرسائل لكل روم


@client.event
async def on_ready():
    print(f"شغال: {client.user}")


@client.event
async def on_message(message):
    # يرد بس إذا أحد سوى له منشن
    role = message.guild.self_role if message.guild else None
    if message.author.bot or (client.user not in message.mentions and role not in message.role_mentions):
        return
    print("وصلني منشن")

    text = message.clean_content.replace(f"@{message.guild.me.display_name}" if message.guild else f"@{client.user.name}", "").strip()
    if not text:
        return

    msgs = history.get(message.channel.id, []) + [{"role": "user", "content": text}]
    try:
        async with message.channel.typing():
            res = await ai.chat.completions.create(
                model="openai/gpt-oss-120b",
                max_completion_tokens=2000,
                messages=[{"role": "system", "content": "أنت مساعد ودود داخل سيرفر ديسكورد. ردودك قصيرة."}] + msgs,
            )
        reply = res.choices[0].message.content
        if not reply:
            raise ValueError("رد فاضي")
    except Exception as e:
        print(e)
        await message.reply("صار خطأ، جرب مرة ثانية.")
        return

    history[message.channel.id] = (msgs + [{"role": "assistant", "content": reply}])[-10:]
    # حد ديسكورد 2000 حرف للرسالة
    for i in range(0, len(reply), 2000):
        await message.channel.send(reply[i:i + 2000], allowed_mentions=discord.AllowedMentions.none())


client.run(os.environ["DISCORD_TOKEN"])
