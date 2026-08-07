import os
import telebot
from groq import Groq

BOT_TOKEN = os.environ.get("BOT_TOKEN")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

bot = telebot.TeleBot(BOT_TOKEN)
client = Groq(api_key=GROQ_API_KEY)

user_context = {}

SYSTEM_PROMPT = {
    "role": "system",
    "content": (
        "Ты — PlotSmith iBot, эксперт по мобильной разработке, программированию и настройке систем.\n"
        "ПРАВИЛА ИНСТРУКЦИИ:\n"
        "1. Отвечай максимально КРАТКО, четко и по делу, без приветственного клише и лишней воды.\n"
        "2. Весь код, конфиги и скрипты ВСЕГДА оборачивай в стандартные блоки Markdown с указанием языка "
        "(например, ```java ... ```, ```kotlin ... ```, ```bash ... ```, ```xml ... ```).\n"
        "3. Вне блоков кода НЕ используй хаотичные спецсимволы, пиши обычным понятным текстом.\n"
        "4. Учитывай контекст предыдущих сообщений пользователя для точных ответов."
    )
}

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    chat_id = message.chat.id
    user_context[chat_id] = []
    bot.send_message(
        chat_id, 
        "Привет! Я PlotSmith iBot. Задавай любой вопрос по коду или разработке!"
    )

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    chat_id = message.chat.id
    user_text = message.text

    if chat_id not in user_context:
        user_context[chat_id] = []

    user_context[chat_id].append({"role": "user", "content": user_text})

    if len(user_context[chat_id]) > 12:
        user_context[chat_id] = user_context[chat_id][-12:]

    messages = [SYSTEM_PROMPT] + user_context[chat_id]

    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.5,
            max_tokens=1024,
        )
        bot_response = completion.choices[0].message.content
        user_context[chat_id].append({"role": "assistant", "content": bot_response})
        bot.reply_to(message, bot_response, parse_mode="Markdown")
    except Exception as e:
        try:
            bot.reply_to(message, bot_response)
        except:
            bot.reply_to(message, f"Ошибка при обработке запроса: {e}")

bot.polling(none_stop=True)
