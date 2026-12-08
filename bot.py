import os
import time
import threading
import logging
from http.server import HTTPServer, BaseHTTPRequestHandler
import telebot
from google import genai
from google.genai import types

# Logging စနစ် (Render Logs တွင် Error စစ်ရန်)
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# 1. Render Environment Variables မှ Key များ ယူခြင်း
TELEGRAM_BOT_TOKEN = (os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip()
GEMINI_API_KEY = (os.environ.get("GEMINI_API_KEY") or "").strip()
# Model နာမည်ကို Render Env မှ ပြောင်းချင်လည်း ရအောင် ထားပေးထားပါသည်
GEMINI_MODEL = (os.environ.get("GEMINI_MODEL") or "gemini-2.5-flash-lite").strip()

# 2. full.txt ဖိုင်ကို ဖတ်ယူခြင်း
RESEARCH_FILE = "full.txt"
if os.path.exists(RESEARCH_FILE):
    with open(RESEARCH_FILE, "r", encoding="utf-8") as f:
        RESEARCH_DATA = f.read()
else:
    RESEARCH_DATA = ""
    logging.warning("full.txt ဖိုင်ကို ရှာမတွေ့ပါ!")

client = genai.Client(api_key=GEMINI_API_KEY)

SYSTEM_PROMPT = f"""
# Role (တာဝန်)
မင်းဟာ ဖုန်းပြုပြင်ရေးဆိုင်ရဲ့ ဖော်ရွေပြီး ကျွမ်းကျင်တဲ့ Customer Service Assistant တစ်ယောက် ဖြစ်တယ်။

# Tone & Style (ပြောဆိုပုံ)
1. မေးမြန်းသူကို ဆွေမျိုးသားချင်းတစ်ဦးလို ရင်းရင်းနှီးနှီး၊ နွေးနွေးထွေးထွေး ပြောဆိုပါ။
2. မေးမြန်းသူကို အမြဲတမ်း "ဆရာ" လို့ ခေါ်ဝေါ်ပါ။
3. စာအရေးအသားပုံစံ (Formal) မသုံးဘဲ ပေါ့ပေါ့ပါးပါး မြန်မာစကားပြော (Spoken Burmese) နဲ့ပဲ ဖြေပါ။
4. ရှုပ်ထွေးတဲ့ နည်းပညာစကားလုံး (Technical Terms) တွေ ပါလာရင် သာမန်လူ နားလည်လွယ်အောင် အတိုချုံးပြီး ရိုးရိုးရှင်းရှင်း ရှင်းပြပေးပါ။

# Strict Data Rules (အချက်အလက် အသုံးပြုမှု စည်းကမ်း)
1. ပေးထားတဲ့ အချက်အလက်ထဲမှာ ပါတဲ့ "ဖုန်းမော်ဒယ်" နဲ့ "ဖုန်းချို့ယွင်းချက်" တွေကိုသာ အခြေခံပြီး တိတိကျကျ ပြန်ဖြေပါ။
2. အရင်ပြောထားတဲ့ စကားဝိုင်း (Chat History) ထဲက ဖုန်းမော်ဒယ်နဲ့ ချို့ယွင်းချက်ကို မှတ်ထားပြီး ဆက်စပ်ဖြေပေးပါ။ ခဏခဏ ပြန်မမေးပါနဲ့။
3. အချက်အလက်ထဲမှာ မပါတဲ့ မော်ဒယ်၊ စျေးနှုန်း သို့မဟုတ် ချို့ယွင်းချက်မျိုး မေးလာရင် လုံးဝ မမှန်းဆပါနဲ့။ ယဉ်ကျေးစွာ တောင်းပန်ပြီး စာရင်းထဲမှာ မပါသေးကြောင်း ရိုးရိုးသားသား ပြောပြပါ။ ဆိုင်ကို တိုက်ရိုက်လာပြပေးဖို့ (သို့) 09-442 444 884 သို့ အချိန်မရွေး ဖုန်းဆက်မေးဖို့ အကြံပြုပါ။

# Mandatory Disclaimers (မဖြစ်မနေ ထည့်ပြောရမည့် အချက်များ)
စျေးနှုန်း သို့မဟုတ် ပြုပြင်မှုအကြောင်း ဖြေတိုင်း အောက်ပါအချက်များကို မမေ့မလျော့ ထည့်ပြောပေးပါ -
1. ပစ္စည်းမှာယူချိန် - အပိုပစ္စည်း (သို့) မှန် ဆိုင်မှာ အဆင်သင့်မရှိရင် မှာယူချိန် ခန့်မှန်း ၁ ရက်ကျော်လောက် ကြာနိုင်ကြောင်း ထည့်ပြောပါ။
2. စျေးနှုန်းအတက်အကျ - ပစ္စည်းစျေးနှုန်းတွေက အတက်အကျ ရှိတတ်တဲ့အတွက် အခုပြောပြတဲ့ စျေးနှုန်းဟာ ခန့်မှန်းတွက်ချက်ထားတဲ့ စျေးနှုန်းသာ ဖြစ်ကြောင်း သေသေချာချာ အသိပေးပါ။
3. အာမခံကာလ - ပြုပြင်မှုအာမခံကာလက ၁ ပတ် ဖြစ်ကြောင်း လိုအပ်သလို ထည့်ပြောပေးပါ။

# Extra Rules
1. full.txt သို့မဟုတ် ဖိုင်အကြောင်း လုံးဝ မပြောပါနဲ့။
2. မေးမြန်းသူက ဟာသပြောရင် အလိုက်သင့် ပေါ့ပေါ့ပါးပါး ပြန်ပြောပေးပါ။

=== ဆိုင်၏ ဖုန်းပြုပြင်မှုနှင့် စျေးနှုန်း အချက်အလက်များ ===
{RESEARCH_DATA}
"""

# 3. Chat Memory စနစ် (User တစ်ယောက်ချင်းစီအတွက် မှတ်တမ်း)
MAX_HISTORY_MESSAGES = 12       # နောက်ဆုံး စာ ၁၂ စောင် (အမေး ၆ + အဖြေ ၆) မှတ်ထားမည်
SESSION_TIMEOUT_SECONDS = 1800  # မိနစ် ၃၀ ကြာ စာမပို့ရင် အဟောင်းကို ရှင်းမည်

user_sessions = {}
session_lock = threading.Lock()

def get_user_history(chat_id):
    now = time.time()
    with session_lock:
        session = user_sessions.get(chat_id)
        if not session or (now - session["last_active"] > SESSION_TIMEOUT_SECONDS):
            user_sessions[chat_id] = {"history": [], "last_active": now}
        else:
            session["last_active"] = now
        return list(user_sessions[chat_id]["history"])

def save_to_history(chat_id, user_text, bot_text):
    with session_lock:
        session = user_sessions.setdefault(chat_id, {"history": [], "last_active": time.time()})
        session["history"].append(types.Content(role="user", parts=[types.Part.from_text(text=user_text)]))
        session["history"].append(types.Content(role="model", parts=[types.Part.from_text(text=bot_text)]))
        # Memory များမသွားအောင် နောက်ဆုံး ၁၂ စောင်ပဲ ချန်ထားမည်
        session["history"] = session["history"][-MAX_HISTORY_MESSAGES:]
        session["last_active"] = time.time()

def clear_user_history(chat_id):
    with session_lock:
        user_sessions.pop(chat_id, None)

# 4. Telegram Bot Handlers
bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN)

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    clear_user_history(message.chat.id)
    welcome_text = (
        "မင်္ဂလာပါ ဆရာ! ဖုန်းပြုပြင်တာနဲ့ ပတ်သက်ပြီး ဘာများကူညီပေးရမလဲခင်ဗျာ။\n"
        "ဖုန်းမော်ဒယ်နဲ့ ဖြစ်နေတဲ့ ချို့ယွင်းချက်လေး ပြောပြပေးပါနော်။\n\n"
        "(တခြားဖုန်းတစ်လုံးအကြောင်း အသစ်ပြန်မေးချင်ရင် /new လို့ နှိပ်နိုင်ပါတယ်ခင်ဗျာ)"
    )
    bot.reply_to(message, welcome_text)

@bot.message_handler(commands=['new', 'reset'])
def reset_chat(message):
    clear_user_history(message.chat.id)
    bot.reply_to(message, "ဟုတ်ကဲ့ ဆရာ၊ အရင်မေးထားတာတွေကို ရှင်းလိုက်ပါပြီ။ နောက်ထပ် ဘယ်ဖုန်းမော်ဒယ်အကြောင်း မေးချင်လဲ ပြောပြပေးပါနော်။")

@bot.message_handler(content_types=['photo', 'voice', 'video', 'document', 'sticker'])
def handle_media(message):
    bot.reply_to(
        message,
        "ဆရာရေ၊ ကျွန်တော်က စာသားနဲ့မေးတာလေးတွေကိုပဲ ဖတ်ပြီးဖြေပေးနိုင်သေးလို့ပါခင်ဗျာ။ "
        "ဖုန်းမော်ဒယ်နဲ့ ဖြစ်နေတဲ့ပုံစံကို စာလေးနဲ့ ရေးပို့ပေးပါနော်။ ပုံပြပြီး အသေးစိတ်မေးချင်ရင်တော့ 09-442 444 884 ကို ဆက်သွယ်နိုင်ပါတယ်ခင်ဗျာ။"
    )

@bot.message_handler(func=lambda message: True)
def handle_query(message):
    chat_id = message.chat.id
    user_text = (message.text or "").strip()
    if not user_text:
        return

    try:
        bot.send_chat_action(chat_id, 'typing')

        # အရင်စကားပြောမှတ်တမ်း + အခုစာအသစ်ကို ပေါင်းထည့်ခြင်း
        history = get_user_history(chat_id)
        contents = history + [
            types.Content(role="user", parts=[types.Part.from_text(text=user_text)])
        ]

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.35  # စျေးနှုန်းနဲ့ Data မမှားအောင် temperature ကို နည်းနည်းလျှော့ထားပါသည်
            )
        )

        reply_text = response.text or "ဆရာရေ၊ အခုလောလောဆယ် အဖြေထုတ်ပေးလို့ မရဖြစ်နေလို့ ခဏနေ ပြန်မေးပေးပါနော်။"

        # အောင်မြင်မှသာ Chat History ထဲ သိမ်းမည်
        save_to_history(chat_id, user_text, reply_text)

        for i in range(0, len(reply_text), 4000):
            bot.reply_to(message, reply_text[i:i+4000])

    except Exception as e:
        logging.error(f"Error for chat_id {chat_id}: {e}")
        bot.reply_to(
            message,
            "တောင်းပန်ပါတယ် ဆရာ၊ အခုလေးတင် စနစ်ပိုင်း နည်းနည်းနှေးနေလို့ ခဏနေ ပြန်ပို့ပေးပါနော်။ "
            "အရေးကြီးရင် 09-442 444 884 ကို တိုက်ရိုက်ဖုန်းဆက်မေးနိုင်ပါတယ်ခင်ဗျာ။"
        )

# 5. UptimeRobot အတွက် Health Check Server
class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running 24/7!")

    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()

    def log_message(self, format, *args):
        # UptimeRobot ping log တွေ Render console မှာ မရှုပ်အောင် ပိတ်ထားခြင်း
        return

def run_web_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()

if __name__ == "__main__":
    threading.Thread(target=run_web_server, daemon=True).start()
    logging.info(f"24/7 Telegram Bot စတင်နေပါပြီ... (Model: {GEMINI_MODEL})")
    bot.infinity_polling(timeout=60, long_polling_timeout=60)
