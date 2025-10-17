from telebot import TeleBot
from logic import text_to_image
import time

bot = TeleBot("7913448899:AAG_naSZlVR9Rk2JTOtSfRfLDYboeRmN9tI")

# Удаляем вебхук перед запуском
bot.remove_webhook()

@bot.message_handler(commands=['start'])
def start_command(message):
    bot.send_message(message.chat.id, """Привет! Я бот для генерации изображений с помощью AI 🎨

Просто отправь мне текстовое описание того, что хочешь увидеть на картинке, и я создам её для тебя!

Пример: "Красный спортивный автомобиль на закате"

Команды:
/info - информация о боте
/generate - сгенерировать изображение
""")

@bot.message_handler(commands=['info'])
def info_command(message):
    bot.send_message(message.chat.id, """
🤖 **Информация о боте:**

• Генерация изображений через FusionBrain AI
• Поддерживает любые текстовые запросы на русском и английском
• Время генерации: 30-60 секунд
• Размер изображения: 1024x1024 px

Просто напиши описание картинки или используй /generate
""", parse_mode='Markdown')

@bot.message_handler(commands=['generate'])
def generate_command(message):
    bot.send_message(message.chat.id, "📝 Введите описание изображения:")
    bot.register_next_step_handler(message, process_generation)

@bot.message_handler(content_types=['text'])
def handle_text(message):
    # Если пользователь просто отправил текст (не команду), генерируем изображение
    process_generation(message)

def process_generation(message):
    prompt = message.text
    user_id = message.from_user.id
    
    # Отправляем сообщение о начале генерации
    status_msg = bot.send_message(message.chat.id, "🔄 Генерация изображения... Пожалуйста, подождите 30-60 секунд")
    
    try:
        # Создаем уникальное имя файла
        filename = f"image_{user_id}_{int(time.time())}.jpg"
        
        # Генерируем изображение через logic.py
        success = text_to_image(prompt, filename)
        
        if success:
            # Отправляем изображение пользователю
            with open(f"AI Telegram/{filename}", 'rb') as photo:
                bot.send_photo(message.chat.id, photo, 
                             caption=f"🎨 Ваше изображение по запросу:\n\"{prompt}\"")
            
            # Удаляем сообщение о статусе
            bot.delete_message(message.chat.id, status_msg.message_id)
            
        else:
            bot.edit_message_text("❌ Ошибка при генерации изображения. Попробуйте другой запрос", 
                                message.chat.id, status_msg.message_id)
            
    except Exception as e:
        bot.edit_message_text("❌ Произошла ошибка. Попробуйте позже", 
                            message.chat.id, status_msg.message_id)
        print(f"Error: {e}")

bot.infinity_polling()