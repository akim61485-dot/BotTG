import os
import sys
import requests
import telebot

# Читаем из переменных окружения (для GitHub Actions), либо из локальных файлов/ввода
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
if not GROQ_API_KEY:
    if os.path.exists("groq_key.txt"):
        with open("groq_key.txt", "r") as f:
            GROQ_API_KEY = f.read().strip()
    else:
        GROQ_API_KEY = input("Вставьте ваш API-ключ Groq: ").strip()

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
if not TELEGRAM_TOKEN:
    if os.path.exists("token.txt"):
        with open("token.txt", "r") as f:
            TELEGRAM_TOKEN = f.read().strip()
    else:
        TELEGRAM_TOKEN = input("Вставьте токен Telegram-бота: ").strip()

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

print("\n[+] Бот успешно запущен!\n")
bot.polling(non_stop=True)
