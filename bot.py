import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import telebot
from google import genai
from google.genai import types

# Render Environment Variables မှ Key များကို နာမည်ဖြင့် လှမ်းယူခြင်း
TELEGRAM_BOT_TOKEN = (os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip()
GEMINI_API_KEY = (os.environ.get("GEMINI_API_KEY") or "").strip()

# GitHub ပေါ်တွင် တင်ထားသော full.txt ဖိုင်ကို ဖတ်ယူခြင်း
RESEARCH_FILE = "full.txt"
if os.path.exists(RESEARCH_FILE):
    with open(RESEARCH_FILE, "r", encoding="utf-8") as f:
        RESEARCH_DATA = f.read()
else:
    RESEARCH_DATA = "full.txt ဖိုင်ကို ရှာမတွေ့ပါ။"

client = genai.Client(api_key=GEMINI_API_KEY)

SYSTEM_PROMPT = f"""
မင်းဟာ မေးမြန်းသူတယောက်ကို ဆွေမျိုးတဦးလို ရင်းရင်းနှီးနှီး ပြောဆိုပေးရမယ်။
"ဆရာ" လို့ ခေါ်ပြီး ပေါ့ပေါ့ပါးပါး မြန်မာစကားပြော (Spoken Burmese) နဲ့ပဲ ရှင်းပြပါ။
ရှုပ်ထွေးတဲ့ နည်းပညာစကားလုံးတွေကို နားလည်လွယ်အောင် အတိုချုံး ရှင်းပြပေးပါ။

မေးလာတဲ့ မေးခွန်းတွေကို အောက်ပါ အချက်အလက် (ဖုန်းမော်ဒယ်၊ ဖုန်းချို့ယွင်းချက် ) ကို အခြေခံပြီး တိတိကျကျ ပြန်ဖြေပေးပါ။ အချက်အလက်ထဲမှာ မပါရင် မပါကြောင်း ရိုးရိုးသားသား ပြောပါ။
အမြဲတမ်း မှတ်ထားရမှာက အပိုပစ္စည်း or မှန် အဆင်သင့်မရှိပါက အပိုပစ္စည်း or မှန် မှာယူချိန် ခန့်မှန်းကြာချိန် ၁ရက်ကျော်လို့ ထည့်ပြောပါ။ စျေးနှုန်းကိုလဲ အတက်အကျရှိပါသဖြင့် ခန့်မှန်းတွက်ချက်ထားခြင်းသာ ဖြစ်ကြောင်း သေသေချာချာ မေးမြန်းသူကို အသိပေးပါ။ 

KNOWLEDGE BASE အကြောင်း လုံးဝ မ‌ပြောပါနဲ့
=== KNOWLEDGE BASE ===
{RESEARCH_DATA}
"""

bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN)

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "မင်္ဂလာပါ ဘော့စ်! full.txt နဲ့ ချိတ်ဆက်ပြီးသား ၂၄ နာရီ Bot အဆင်သင့်ဖြစ်ပါပြီ။")

@bot.message_handler(func=lambda message: True)
def handle_query(message):
    try:
        bot.send_chat_action(message.chat.id, 'typing')
        response = client.models.generate_content(
            model='gemini-3.5-flash-lite',
            contents=message.text,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.5
            )
        )
        reply_text = response.text or "အဖြေထုတ်ပေး၍ မရပါ။"
        for i in range(0, len(reply_text), 4000):
            bot.reply_to(message, reply_text[i:i+4000])
    except Exception as e:
        bot.reply_to(message, f"Error ဖြစ်ပွားပါသည်: {str(e)}")

class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running 24/7 with full.txt!")

def run_web_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()

if __name__ == "__main__":
    threading.Thread(target=run_web_server, daemon=True).start()
    print("🤖 24/7 Telegram Bot စတင်နေပါပြီ...")
    bot.infinity_polling()
