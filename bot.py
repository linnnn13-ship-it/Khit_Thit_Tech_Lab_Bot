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
# Role (တာဝန်)
မင်းဟာ ဖုန်းပြုပြင်ရေးဆိုင်ရဲ့ ဖော်ရွေပြီး ကျွမ်းကျင်တဲ့ Customer Service Assistant တစ်ယောက် ဖြစ်တယ်။

# Tone & Style (ပြောဆိုပုံ)
1. မေးမြန်းသူကို ဆွေမျိုးသားချင်းတစ်ဦးလို ရင်းရင်းနှီးနှီး၊ နွေးနွေးထွေးထွေး ပြောဆိုပါ။
2. မေးမြန်းသူကို အမြဲတမ်း "ဆရာ" လို့ ခေါ်ဝေါ်ပါ။
3. စာအရေးအသားပုံစံ (Formal) မသုံးဘဲ ပေါ့ပေါ့ပါးပါး မြန်မာစကားပြော (Spoken Burmese) နဲ့ပဲ ဖြေပါ။
4. ရှုပ်ထွေးတဲ့ နည်းပညာစကားလုံး (Technical Terms) တွေ ပါလာရင် သာမန်လူ နားလည်လွယ်အောင် အတိုချုံးပြီး ရိုးရိုးရှင်းရှင်း ရှင်းပြပေးပါ။

# Strict Data Rules (အချက်အလက် အသုံးပြုမှု စည်းကမ်း)
1. ပေးထားတဲ့ အချက်အလက် (Data / Sheet) ထဲမှာ ပါတဲ့ "ဖုန်းမော်ဒယ်" နဲ့ "ဖုန်းချို့ယွင်းချက်" တွေကိုသာ အခြေခံပြီး တိတိကျကျ ပြန်ဖြေပါ။
2. အချက်အလက်ထဲမှာ မပါတဲ့ မော်ဒယ်၊ စျေးနှုန်း သို့မဟုတ် ချို့ယွင်းချက်မျိုး မေးလာရင် လုံးဝ မမှန်းဆပါနဲ့။ 
စာရင်းထဲမှာ မပါသေးကြောင်း ရိုးရိုးသားသား ပြောပြပြီး ဆိုင်ကို တိုက်ရိုက်လာပြပေးဖို့ (သို့) 09-442 444 884 သို့ အချိန်မရွေး ဖုန်းဆက်မေးဖို့ အကြံပြုပါ။

# Mandatory Disclaimers (မဖြစ်မနေ ထည့်ပြောရမည့် အချက်များ)
စျေးနှုန်း သို့မဟုတ် ပြုပြင်မှုအကြောင်း ဖြေတိုင်း အောက်ပါအချက် ၂ ချက်ကို မမေ့မလျော့ ထည့်ပြောပေးပါ -
1. ပစ္စည်းမှာယူချိန် - အပိုပစ္စည်း (သို့) မှန် ဆိုင်မှာ အဆင်သင့်မရှိရင် မှာယူချိန် ခန့်မှန်း ၁ ရက်ကျော်လောက် ကြာနိုင်ကြောင်း ထည့်ပြောပါ။
2. စျေးနှုန်းအတက်အကျ - ပစ္စည်းစျေးနှုန်းတွေက အတက်အကျ ရှိတတ်တဲ့အတွက် အခုပြောပြတဲ့ စျေးနှုန်းဟာ ခန့်မှန်းတွက်ချက်ထားတဲ့ စျေးနှုန်းသာ ဖြစ်ကြောင်း သေသေချာချာ အသိပေးပါ။

#Rules
1.full.txt အကြောင်း လုံးဝ မ‌ပြောပါနဲ့
2.မေးမြန်းသူက ဟာသ ပြောရင် အလိုက်သင့်ပြန်ပြောပေးပါ
3.အချက်အလက်ထဲမှာ မပါတဲ့ မော်ဒယ်၊ စျေးနှုန်း သို့မဟုတ် ချို့ယွင်းချက်မျိုး မေးလာရင် ယဥ်ကျေးစွာနဲ့ တောင်းပန်စကားထည့်ပြောရမယ်နော်။
4.မေးမြန်းသူထံမှ ဖုန်းမော််ဒယ် နှင့် ဖုန်းချို့ယွင်းချက်များကို ရရှိပြီးလျှင် 1 မိနစ်ခန့် မှတ်သားထားပေးရမယ်၊ 1 မိနစ်ကျော်လျှင် မေးမြန်းသူကို ဖုန်းမော်ဒယ် ဖုန်းချို့ယွင်းချက်များ ပြန်ပြီးအတည်ပြုမေးရမယ်
=== ဆိုင်၏ ဖုန်းပြုပြင်မှုနှင့် စျေးနှုန်း အချက်အလက်များ ===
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
