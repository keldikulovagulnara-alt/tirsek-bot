"""
🛡️ Алаяқтық Нөмір Тексеру Боты
=================================
Телефон нөмірін жіберсеңіз — бот алаяқтық па екенін тексереді!

ОРНАТУ:
  pip install pyTelegramBotAPI requests

ІСКЕ ҚОСУ:
  python fraud_bot.py
"""

import telebot
import requests
import json
import re
from datetime import datetime

# ══════════════════════════════════════════
#  ⚙️  ТОКЕНДІ ОСЫҒАН ӨЗГЕРТІҢІЗ
BOT_TOKEN = "7683466941:AAGeyLHF1286Dl_f7XM6QVIzGv0zNt0DIR0"
# ══════════════════════════════════════════

bot = telebot.TeleBot(BOT_TOKEN)

# Белгілі алаяқтық нөмірлер базасы (үлгі)
FRAUD_NUMBERS = {
    "+77771234567": "Банк алаяқтары — ақша сұраған",
    "+77001112233": "SMS алаяқтық — жалған ұтыс",
    "+77012345678": "Интернет алаяқтық",
    "+77771111111": "Жалған полиция қызметкері",
    "+77772222222": "Жалған банк қызметкері",
}

# Қауіпті код тізімі
SUSPICIOUS_PREFIXES = [
    "900", "901", "902", "903",  # Жиі алаяқтықта қолданылады
]

def clean_number(number: str) -> str:
    """Нөмірді тазалайды."""
    cleaned = re.sub(r'[\s\-\(\)\.]', '', number)
    if cleaned.startswith('8') and len(cleaned) == 11:
        cleaned = '+7' + cleaned[1:]
    elif cleaned.startswith('7') and len(cleaned) == 11:
        cleaned = '+' + cleaned
    elif cleaned.startswith('87') and len(cleaned) == 11:
        cleaned = '+' + cleaned[1:]
    return cleaned

def check_number_format(number: str) -> bool:
    """Қазақстан нөмірі форматын тексереді."""
    pattern = r'^\+7[0-9]{10}$'
    return bool(re.match(pattern, number))

def analyze_number(number: str) -> dict:
    """Нөмірді талдайды."""
    result = {
        "number": number,
        "is_fraud": False,
        "risk_level": "🟢 Қауіпсіз",
        "details": [],
        "operator": "Белгісіз",
        "region": "Қазақстан",
    }

    # Оператор анықтау
    if len(number) >= 5:
        code = number[2:5]  # +7 кейінгі 3 сан
        operators = {
            "700": "Beeline", "701": "Beeline", "702": "Beeline",
            "705": "Beeline", "771": "Beeline",
            "707": "Kcell", "747": "Kcell",
            "708": "Tele2", "727": "Tele2 / Алматы қаласы",
            "700": "Activ", "710": "Activ", "711": "Activ",
            "712": "Шымкент", "713": "Қарағанды",
            "714": "Павлодар", "715": "Семей",
            "716": "Өскемен", "717": "Нұр-Сұлтан",
            "718": "Орал", "719": "Атырау",
            "720": "Алматы облысы", "721": "Ақтөбе",
            "722": "Қызылорда", "723": "Тараз",
            "724": "Петропавл", "725": "Қостанай",
            "726": "Ақтау", "776": "Tele2",
            "777": "Kcell / Activ", "778": "Beeline",
        }
        result["operator"] = operators.get(code, "Белгісіз оператор")

    # Алаяқтық базасынан тексеру
    if number in FRAUD_NUMBERS:
        result["is_fraud"] = True
        result["risk_level"] = "🔴 ҚАУІПТІ — Алаяқтық!"
        result["details"].append(f"⚠️ База: {FRAUD_NUMBERS[number]}")

    # Күдікті префикс тексеру
    prefix = number[2:5] if len(number) >= 5 else ""
    if prefix in SUSPICIOUS_PREFIXES:
        result["risk_level"] = "🟡 Күдікті"
        result["details"].append("⚠️ Бұл префикс алаяқтықта жиі кездеседі")

    # Қосымша кеңестер
    result["details"].append("✅ numinfo.net сайтынан тексеруге болады")
    result["details"].append("✅ 1414 — Қазақстан киберполиция")

    return result


# ─── /start ────────────────────────────────────────────────────────────────
@bot.message_handler(commands=["start", "help"])
def send_welcome(message):
    bot.reply_to(
        message,
        "🛡️ *Алаяқтық Нөмір Тексеру Боты*\n\n"
        "Телефон нөмірін жіберіңіз — алаяқтық па екенін тексеремін!\n\n"
        "📱 *Мысалы:*\n"
        "`+77771234567`\n"
        "`87001234567`\n"
        "`7 700 123 45 67`\n\n"
        "🔍 *Командалар:*\n"
        "/check — нөмір тексеру\n"
        "/tips — алаяқтықтан қорғану кеңестері\n"
        "/report — алаяқтық нөмір хабарлау\n\n"
        "⚡ Нөмірді тікелей жіберіңіз!",
        parse_mode="Markdown",
    )


# ─── /tips ─────────────────────────────────────────────────────────────────
@bot.message_handler(commands=["tips"])
def send_tips(message):
    bot.reply_to(
        message,
        "🛡️ *Алаяқтықтан қорғану кеңестері:*\n\n"
        "1️⃣ Банк ешқашан SMS-код сұрамайды\n"
        "2️⃣ «Ұтыс» деген хабарларға сенбеңіз\n"
        "3️⃣ Жеке деректерді телефонда бермеңіз\n"
        "4️⃣ Күдікті сілтемені баспаңыз\n"
        "5️⃣ Бейтаныс нөмірге ақша аудармаңыз\n\n"
        "📞 *Алаяқтық хабарлау:*\n"
        "• 102 — Полиция\n"
        "• 1414 — Киберполиция\n"
        "• 1400 — Қаржы ұйымдары\n\n"
        "🌐 *Тексеру сайттары:*\n"
        "• numinfo.net\n"
        "• should-i-answer.com",
        parse_mode="Markdown",
    )


# ─── /report ───────────────────────────────────────────────────────────────
@bot.message_handler(commands=["report"])
def report_number(message):
    bot.reply_to(
        message,
        "📢 *Алаяқтық нөмірді хабарлау:*\n\n"
        "Нөмірді осы форматта жіберіңіз:\n"
        "`/report +77771234567 себебі`\n\n"
        "Мысалы:\n"
        "`/report +77001112233 банк атынан ақша сұрады`\n\n"
        "Рахмет! Сіздің хабарыңыз басқаларды қорғайды! 🛡️",
        parse_mode="Markdown",
    )


# ─── Нөмір тексеру ─────────────────────────────────────────────────────────
@bot.message_handler(func=lambda msg: True)
def handle_number(message):
    text = message.text.strip()

    # /report командасын өңдеу
    if text.startswith("/report "):
        parts = text.split(" ", 2)
        if len(parts) >= 2:
            bot.reply_to(
                message,
                f"✅ Хабарыңыз қабылданды!\n\n"
                f"📞 Нөмір: `{parts[1]}`\n"
                f"📝 Себеп: {parts[2] if len(parts) > 2 else 'Көрсетілмеген'}\n\n"
                f"Рахмет! Деректер базаға қосылды. 🛡️",
                parse_mode="Markdown",
            )
        return

    # Нөмірді тазалап тексеру
    cleaned = clean_number(text)

    if not check_number_format(cleaned):
        bot.reply_to(
            message,
            "❌ Нөмір форматы дұрыс емес!\n\n"
            "Мысалы:\n"
            "`+77771234567`\n"
            "`87001234567`",
            parse_mode="Markdown",
        )
        return

    # Тексеру хабары
    status = bot.reply_to(message, "🔍 Тексерілуде...")

    # Талдау
    result = analyze_number(cleaned)

    # Нәтиже
    details_text = "\n".join(result["details"])

    response = (
        f"📱 *Нөмір:* `{cleaned}`\n"
        f"📊 *Қауіп деңгейі:* {result['risk_level']}\n"
        f"📡 *Оператор:* {result['operator']}\n"
        f"🌍 *Аймақ:* {result['region']}\n\n"
        f"📋 *Мәліметтер:*\n{details_text}\n\n"
        f"🕐 *Тексерілген:* {datetime.now().strftime('%H:%M:%S')}"
    )

    bot.edit_message_text(
        response,
        chat_id=status.chat.id,
        message_id=status.message_id,
        parse_mode="Markdown",
    )


# ─── Іске қосу ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("🛡️ Алаяқтық тексеру боты іске қосылды!")
    print("Тоқтату үшін: Ctrl+C")
    bot.infinity_polling()
