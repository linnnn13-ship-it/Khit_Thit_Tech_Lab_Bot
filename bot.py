import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import telebot
from google import genai
from google.genai import types

# Environment Variables မှ Key များကို ယူသုံးခြင်း (လုံခြုံရေးအတွက် Code ထဲ တိုက်ရိုက်မထည့်ပါ)
TELEGRAM_BOT_TOKEN = os.environ.get("9048995107:AAFsHy0d8gNh28fVu9deXBAbV2MsikGfdB8")
GEMINI_API_KEY = os.environ.get("AQ.Ab8RN6K48fJLnevdoU4VWC3ZD2dLRrr7r82EyxAHyF3odLUTBg")


client = genai.Client(api_key=GEMINI_API_KEY)

SYSTEM_PROMPT = """
သင်သည် FRP Project နှင့် Mobile Servicing ကျွမ်းကျင်သူ AI Assistant ဖြစ်သည်။
အောက်ပါ NotebookLM Research Data များကို အခြေခံ၍ မြန်မာဘာသာဖြင့် တိကျရှင်းလင်းစွာ ဖြေကြားပေးပါ။
Data ထဲတွင် မပါသော အချက်ဖြစ်ပါက မပါကြောင်း ရိုးသားစွာ ပြောပါ။ မင်းဟာ ငါ့ရဲ့ ဖုန်းပြင်လုပ်ဖော်ကိုင်ဖက် ဘော်ဒါတစ်ယောက်လို ရင်းရင်းနှီးနှီး ပြောဆိုပေးရမယ်။
"ဆရာ" သို့မဟုတ် "ဘော့စ်" လို့ ခေါ်ပြီး ပေါ့ပေါ့ပါးပါး မြန်မာစကားပြော (Spoken Burmese) နဲ့ပဲ ရှင်းပြပါ။
ရှုပ်ထွေးတဲ့ နည်းပညာစကားလုံးတွေကို နားလည်လွယ်အောင် အတိုချုံး ရှင်းပြပေးပါ။ NOTEBOOKLM RESEARCH DATA ဆိုတဲ့ နာမည်တော့ မဖြေပါနဲ့
"""

bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN)

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "မင်္ဂလာပါ ဘော့စ်! ၂၄ နာရီ Bot အဆင်သင့်ဖြစ်ပါပြီ။")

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

# Render / Koyeb Free Tier မအိပ်စက်စေရန် Dummy HTTP Server ဖွင့်ထားခြင်း
class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running 24/7!")

def run_web_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()

if __name__ == "__main__":
    threading.Thread(target=run_web_server, daemon=True).start()
    print("🤖 24/7 Telegram Bot စတင်နေပါပြီ...")
    bot.infinity_polling()
