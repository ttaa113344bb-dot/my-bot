import telebot
from telebot import types
import random

# --- الإعدادات الأساسية ---
TOKEN = "8585505288:AAF_yhJnyIUFRBdt99uizTOJHkcGB88-Ruc"
bot = telebot.TeleBot(TOKEN)
BOT_NAME = "هاول"

# محاكي لقاعدة البيانات (في البوتات الضخمة نستخدم MongoDB)
user_data = {} # لتخزين الفلوس والبنك
chat_stats = {} # لتخزين عدد الرسائل (التفاعل)

# --- دالات مساعدة ---
def get_user_bank(user_id):
    if user_id not in user_data:
        user_data[user_id] = {"balance": 1000, "bank": 0}
    return user_data[user_id]

def add_xp(chat_id, user_id, name):
    if chat_id not in chat_stats: chat_stats[chat_id] = {}
    if user_id not in chat_stats[chat_id]: chat_stats[chat_id][user_id] = {"name": name, "msgs": 0}
    chat_stats[chat_id][user_id]["msgs"] += 1

# --- نظام الردود (هاول) ---
@bot.message_handler(func=lambda m: m.text and m.text.startswith(BOT_NAME))
def howl_replies(message):
    responses = ["لبيه؟ 😍", "نعم يا بعد حيّي؟", "هاول معك، آمرني؟", "عيون هاول؟"]
    bot.reply_to(message, random.choice(responses))

# --- نظام التفاعل (توب 20) ---
@bot.message_handler(func=lambda m: m.text == "المتفاعلين")
def top_active(message):
    chat_id = message.chat.id
    if chat_id not in chat_stats or not chat_stats[chat_id]:
        return bot.reply_to(message, "❌ لا يوجد بيانات تفاعل بعد.")
    
    # ترتيب المتفاعلين حسب عدد الرسائل
    sorted_users = sorted(chat_stats[chat_id].items(), key=lambda x: x[1]['msgs'], reverse=True)[:20]
    
    msg = "📊 **قائمة الأكثر تفاعلاً (TOP 20):**\n\n"
    for i, (uid, data) in enumerate(sorted_users, 1):
        msg += f"{i} - {data['name']} -> ({data['msgs']}) رسالة\n"
    
    bot.send_message(chat_id, msg, parse_mode="Markdown")

# --- نظام الألعاب والبنك ---
@bot.message_handler(func=lambda m: m.text == "الألعاب")
def games_list(message):
    msg = "🎮 **قائمة ألعاب هاول:**\n\n" \
          "1️⃣ كت تويت\n" \
          "2️⃣ فلوسي\n" \
          "3️⃣ بنك (إيداع/سحب)\n" \
          "4️⃣ رفع مطور (للمزح)\n" \
          "قريباً: روليت، حجر ورقة مقص!"
    bot.reply_to(message, msg, parse_mode="Markdown")

@bot.message_handler(func=lambda m: m.text == "كت تويت")
def cut_tweet(message):
    questions = [
        "لو خيروك تعيش في غابة أو في جزيرة مهجورة؟",
        "شنو أكثر شيء يخليك تبتسم؟",
        "متى كانت آخر مرة بكيت فيها؟",
        "لو رجع بك الزمن، شنو الشيء اللي بتغيره؟"
    ]
    bot.reply_to(message, f"✨ | {random.choice(questions)}")

@bot.message_handler(func=lambda m: m.text == "فلوسي")
def my_money(message):
    data = get_user_bank(message.from_user.id)
    bot.reply_to(message, f"💰 | أموالك: {data['balance']}$\n🏦 | في البنك: {data['bank']}$")

# --- مراقبة الرسائل العامة (للتفاعل والحماية) ---
@bot.message_handler(func=lambda m: True)
def global_monitor(message):
    # إضافة تفاعل
    add_xp(message.chat.id, message.from_user.id, message.from_user.first_name)
    
    # حماية (منع الروابط)
    if "http" in message.text or "t.me" in message.text:
        status = bot.get_chat_member(message.chat.id, message.from_user.id).status
        if status not in ['administrator', 'creator']:
            bot.delete_message(message.chat.id, message.message_id)

bot.infinity_polling()
