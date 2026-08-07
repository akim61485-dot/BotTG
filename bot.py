import os
import sys
import requests
import telebot

GROQ_FILE = "groq_key.txt"
TOKEN_FILE = "token.txt"

# Загрузка или запрос ключа Groq
if os.path.exists(GROQ_FILE):
    with open(GROQ_FILE, "r") as f:
        GROQ_API_KEY = f.read().strip()
else:
    GROQ_API_KEY = input("Вставьте ваш НОВЫЙ API-ключ Groq (gsk_...): ").strip()
    with open(GROQ_FILE, "w") as f:
        f.write(GROQ_API_KEY)

# Загрузка или запрос токена Telegram
if os.path.exists(TOKEN_FILE):
    with open(TOKEN_FILE, "r") as f:
        TELEGRAM_TOKEN = f.read().strip()
else:
    TELEGRAM_TOKEN = input("Вставьте токен Telegram-бота от @BotFather: ").strip()
    with open(TOKEN_FILE, "w") as f:
        f.write(TELEGRAM_TOKEN)

MODEL_NAME = "llama-3.3-70b-versatile"
bot = telebot.TeleBot(TELEGRAM_TOKEN)

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.send_message(message.chat.id, "Привет! Я бот на базе Groq AI (Llama 3.3 70B). Задавай любой вопрос.")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    chat_id = message.chat.id
    bot.send_chat_action(chat_id, 'typing')

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": "Ты полезный и умный ИИ-ассистент."},
            {"role": "user", "content": message.text}
        ],
        "temperature": 0.7
    }

    try:
        res = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload)
        data = res.json()

        if "choices" in data and len(data["choices"]) > 0:
            reply = data["choices"][0]["message"]["content"]
            bot.send_message(chat_id, reply)
        else:
            err = data.get('error', {}).get('message', 'Неизвестная ошибка')
            bot.send_message(chat_id, f"Ошибка Groq: {err}")
    except Exception as e:
        bot.send_message(chat_id, f"Ошибка: {e}")

print("\n[+] Бот успешно запущен! Напиши ему в Telegram.\n")
bot.polling(non_stop=True)
