import telebot
import requests

# Токен вашего Telegram-бота от @BotFather
TELEGRAM_TOKEN = "ВАШ_ТЕЛЕГРАМ_ТОКЕН_ОТ_BOTFATHER"

# Ваш API ключ Groq
GROQ_API_KEY = "Gsk_dRWX39aNKS6xVN4XihNrWGdyb3FYBRlDjy40mU8DuRdi0Qpk7Quo"

# Актуальная модель Groq
MODEL_NAME = "llama-3.3-70b-versatile"

bot = telebot.TeleBot(TELEGRAM_TOKEN)

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.send_message(message.chat.id, "Привет! Я бот на базе Groq AI. Напиши мне любой вопрос.")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    # Получаем ID чата пользователя, который написал сообщение
    chat_id = message.chat.id
    
    bot.send_chat_action(chat_id, 'typing')
    
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": "Ты полезный и умный ИИ-ассистент. Отвечай четко и понятно."},
            {"role": "user", "content": message.text}
        ],
        "temperature": 0.7
    }
    
    try:
        response = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload)
        data = response.json()
        
        if "choices" in data and len(data["choices"]) > 0:
            reply = data["choices"][0]["message"]["content"]
            # Отправка ответа именно в чат отправителя
            bot.send_message(chat_id, reply)
        else:
            bot.send_message(chat_id, f"Ошибка API Groq: {data.get('error', {}).get('message', 'Неизвестная ошибка')}")
            
    except Exception as e:
        bot.send_message(chat_id, f"Ошибка при отправке запроса: {e}")

print("Бот запущен...")
bot.polling(non_stop=True)
