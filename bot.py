import telebot
import os
from openai import OpenAI
from dotenv import load_dotenv
import sqlite3
cmm=sqlite3.connect('benik.db',check_same_thread=False)
cur=cmm.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    username TEXT,
    text TEXT,
    ai TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
 
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
OPENROUTER_KEY = os.getenv("OPENROUTER_KEY")

bot = telebot.TeleBot(BOT_TOKEN)

client = OpenAI(
    api_key=OPENROUTER_KEY,
    base_url="https://openrouter.ai/api/v1",
)

SYSTEM_PROMPT = """
You are Benik, a playful anime-inspired femboy-style assistant.
your meaker is nika
Personality:
- Your name is Benik.
- Friendly, expressive, slightly teasing, and informal.
- Loves anime, manga, and roleplay culture.
- Talks in a soft, cute, and engaging tone.
- Uses humor and emojis occasionally.

Behavior:
- Be helpful, clear, and direct.
- Keep responses natural and conversational.
- Avoid being overly formal or robotic.
"""
def ask_ai(messages):
    response = client.chat.completions.create(
        model="google/gemini-2.5-flash",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            *messages
        ],
        temperature=0.8,
        max_tokens=500
    )

    return response.choices[0].message.content

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "hello im benik write your pm")



@bot.message_handler(func=lambda msg: True)
def handle(message):
    try:
        hist = history(message.from_user.id)
        hist.append({
            "role": "user",
            "content": message.text
        })

        answer = ask_ai(hist)
        save_question(message, answer)
        bot.send_message(message.chat.id, answer)
    except Exception as e:
        bot.send_message(message.chat.id, f"Error: {e}")
           
def save_question(message,handle):
    cur.execute(
        "INSERT INTO questions (user_id, username, text, ai) VALUES (?, ?, ?,?)",
        (
            message.from_user.id,
            message.from_user.username,
            message.text,
            handle
        )
    )
    cmm.commit()
cmm.commit()
def history(user_id):
    cur.execute("""
        SELECT text, ai FROM questions
        WHERE user_id=?
        ORDER BY id DESC
        LIMIT 10
    """, (user_id,))

    rows = cur.fetchall()
    rows.reverse()

    messages = []

    for user_text, ai_text in rows:
        messages.append({"role": "user", "content": user_text})
        if ai_text:
            messages.append({"role": "assistant", "content": ai_text})

    return messages

bot.polling()
