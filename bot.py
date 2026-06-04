import os
import json
import telebot
from telebot import types
import google.generativeai as genai
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

# ==================== [ CONFIGURATION ] ====================
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_ANON_KEY")

try:
    ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID"))
except (TypeError, ValueError):
    print("❌ ERROR: ADMIN_CHAT_ID မှားယွင်းနေပါသည်။ .env ဖိုင်ကို ပြန်စစ်ပါ။")
    ADMIN_CHAT_ID = None
# ===========================================================

bot = telebot.TeleBot(BOT_TOKEN)
genai.configure(api_key=GEMINI_API_KEY)
ai_model = genai.GenerativeModel('gemini-1.5-flash')
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# ==================== [ LOTM 22 PATHWAYS & CUSTOM STATS ] ====================
# အစ်ကိုတို့ တိုင်ပင်ထားတဲ့အတိုင်း ရွေးချယ်မှုအလိုက် Custom Status တွေ ဒီမှာ သတ်မှတ်ထားပါတယ်
PATHWAYS_DATA = {
    "Seer": {"hp": 90, "mp": 130, "atk": 8, "def": 7, "agi": 12, "desc": "🔮 လျှို့ဝှက်ဆန်းကြယ်မှုနှင့် ဗေဒင်ပညာရှင်"},
    "Apprentice": {"hp": 90, "mp": 140, "atk": 7, "def": 7, "agi": 13, "desc": "🚪 အာကာသနှင့် အတားအဆီးများကို ဖြတ်သန်းသူ"},
    "Marauder": {"hp": 95, "mp": 115, "atk": 10, "def": 8, "agi": 12, "desc": "🧐 အချိန်နှင့် ခိုးယူခြင်းပညာရှင်"},
    "Hunter": {"hp": 125, "mp": 80, "atk": 14, "def": 11, "agi": 11, "desc": "🔥 မီးလျှံနှင့် ထောင်ချောက်ဆင်သူ"},
    "Assassin": {"hp": 100, "mp": 90, "atk": 15, "def": 7, "agi": 15, "desc": "🗡️ အမှောင်ထုနှင့် လုပ်ကြံသတ်ဖြတ်သူ"},
    "Spectator": {"hp": 100, "mp": 145, "atk": 6, "def": 9, "agi": 9, "desc": "👁️ စိတ်ပိုင်းဆိုင်ရာ စောင့်ကြည့်ဝေဖန်သူ"},
    "Secrets Supplicant": {"hp": 110, "mp": 110, "atk": 12, "def": 9, "agi": 10, "desc": "🩸 ကန့်သတ်ချက်မဲ့ လျှို့ဝှက်ဆုတောင်းသူ"},
    "Sailor": {"hp": 115, "mp": 95, "atk": 13, "def": 12, "agi": 11, "desc": "⚡ ပင်လယ်နှင့် မုန်တိုင်းသခင်"},
    "Reader": {"hp": 95, "mp": 130, "atk": 9, "def": 10, "agi": 10, "desc": "📖 ဗဟုသုတနှင့် ပညာရှာဖွေသူ"},
    "Bard": {"hp": 100, "mp": 120, "atk": 10, "def": 10, "agi": 10, "desc": "☀️ အလင်းရောင်နှင့် သီချင်းဆိုသူ"},
    "Corpse Collector": {"hp": 115, "mp": 100, "atk": 11, "def": 12, "agi": 8, "desc": "💀 သေဆုံးခြင်းနှင့် ဝိညာဉ်အဆက်အသွယ်"},
    "Warrior": {"hp": 145, "mp": 60, "atk": 16, "def": 15, "agi": 8, "desc": "🛡️ ခွန်အားနှင့် တိုက်ခိုက်ရေးသမား"},
    "Sleepless": {"hp": 110, "mp": 115, "atk": 11, "def": 11, "agi": 11, "desc": "🌙 အမှောင်ထုနှင့် ကြယ်တာရာစွမ်းအား"},
    "Savant": {"hp": 95, "mp": 135, "atk": 9, "def": 9, "agi": 10, "desc": "⚙️ ဖန်တီးမှုနှင့် စက်မှုပညာရှင်"},
    "Mystery Pryer": {"hp": 90, "mp": 140, "atk": 8, "def": 8, "agi": 11, "desc": "👁️‍淵 လျှို့ဝှက်နက်နဲမှုများကို စူးစမ်းသူ"},
    "Monster": {"hp": 85, "mp": 125, "atk": 7, "def": 7, "agi": 13, "desc": "🎲 ကံတရားနှင့် ကံကြမ္မာကို မြင်နိုင်သူ"},
    "Arbiter": {"hp": 120, "mp": 85, "atk": 13, "def": 13, "agi": 10, "desc": "⚖️ စည်းကမ်းနှင့် တရားဥပဒေစိုးမိုးရေး"},
    "Lawyer": {"hp": 105, "mp": 110, "atk": 11, "def": 11, "agi": 11, "desc": "📜 စကားအသုံးအနှုန်းနှင့် ဟာကွက်ရှာသူ"},
    "Apothecary": {"hp": 100, "mp": 125, "atk": 9, "def": 10, "agi": 11, "desc": "🧪 ဆေးဝါးနှင့် အဆိပ်အတောက်ကျွမ်းကျင်သူ"},
    "Planter": {"hp": 120, "mp": 100, "atk": 10, "def": 12, "agi": 9, "desc": "🌱 သဘာဝနှင့် သက်ရှိများ ပြုစုပျိုးထောင်သူ"},
    "Prisoner": {"hp": 135, "mp": 75, "atk": 14, "def": 13, "agi": 10, "desc": "⛓️ ချုပ်တည်းမှုနှင့် စိတ်ရိုင်းဝင်ခြင်း"},
    "Criminal": {"hp": 120, "mp": 90, "atk": 13, "def": 11, "agi": 11, "desc": "😈 သွေးဆောင်မှုနှင့် အမုန်းတရား"},
}


def generate_ai_task(pathway, sequence):
    prompt = f"""
    You are an expert Game Master for a 'Lord of the Mysteries' RPG. 
    A player from the {pathway} pathway, Sequence {sequence} is requesting a daily Acting task.
    Generate exactly 1 creative, safe, real-life task for them based on their pathway concept.
    - The task must be completely safe, moral, and practical.
    - Output ONLY valid JSON in this format without any markdown wrappers or ```json blocks:
    {{"task": "the task description in Burmese language"}}
    """
    try:
        response = ai_model.generate_content(prompt)
        clean_text = response.text.replace("```json", "").replace("```", "").strip()
        task_data = json.loads(clean_text)
        return task_data.get("task", "ဒီနေ့အတွက် Acting လုပ်ရန် အဆင်သင့်မဖြစ်သေးပါ။")
    except Exception as e:
        print(f"Gemini API Error: {e}")
        return "အမှားအယွင်းရှိသွားသဖြင့် ခေတ္တစောင့်ပြီးမှ ထပ်မံတောင်းဆိုပါ။"


# 🚀 /start Command (လူသစ်ဆိုလျှင် Pathway ၂၂ ခု အရင်ရွေးခိုင်းမည်)
@bot.message_handler(commands=['start'])
def start_game(message):
    user_id = str(message.from_user.id)
    player_check = supabase.table("players").select("*").eq("id", user_id).execute()
    
    if not player_check.data:
        # Pathway ၂၂ ခုကို Grid အလှလေးပြရန် Inline Keyboard ဆောက်ခြင်း
        markup = types.InlineKeyboardMarkup(row_width=3)
        buttons = []
        for name in PATHWAYS_DATA.keys():
            buttons.append(types.InlineKeyboardButton(name, callback_data=f"pathway_{name}"))
        
        # ခလုတ်များကို ၃ ခုစီ တစ်တန်းစီ ညှိထည့်ခြင်း
        markup.add(*buttons)
        
        bot.send_message(
            message.chat.id, 
            "🔮 **[Beyonder စကြာဝဠာမှ ကြိုဆိုပါသည်]**\n\nသင်သည် ကမ္ဘာဦးအမှောင်ထုထဲသို့ ခြေချလိုက်ပြီဖြစ်သည်။ ကျေးဇူးပြု၍ သင်လျှောက်လှမ်းမည့် **Pathway (လမ်းကြောင်း)** ကို ရွေးချယ်ပါ-",
            reply_markup=markup,
            parse_mode="Markdown"
        )
    else:
        p = player_check.data[0]
        bot.reply_to(message, f"မင်္ဂလာပါ Beyonder! သင်သည် စာရင်းသွင်းပြီးသားဖြစ်သည်။\n\n🛡️ **လက်ရှိအခြေအနေ:**\nPathway: {p['pathway']}\nSequence: {p['sequence']}\nHP: {p['hp']}/{p['max_hp']} | MP: {p['mp']}/{p['max_mp']}\nATK: {p['atk']} | DEF: {p['def']} | AGI: {p['agi']}")


# 🎲 /task Command
@bot.message_handler(commands=['task'])
def get_daily_task(message):
    user_id = str(message.from_user.id)
    player_data = supabase.table("players").select("*").eq("id", user_id).execute()
    
    if not player_data.data:
        return bot.reply_to(message, "ကျေးဇူးပြု၍ အရင်ဆုံး `/start` ကိုနှိပ်ပြီး Pathway ရွေးချယ်ပေးပါ။")
    
    p = player_data.data[0]
    task_check = supabase.table("daily_tasks").select("*").eq("player_id", user_id).in_("status", ["pending", "submitted"]).execute()
    
    if task_check.data:
        return bot.reply_to(message, f"⚠️ သင့်မှာ လုပ်ဆောင်ဆဲ Task ရှိနေသေးသည်-\n\n📝: {task_check.data[0]['task_text']}\n\nသက်သေတင်ရန် `/submit` ကို သုံးပါ။")
    
    bot.send_chat_action(message.chat.id, 'typing')
    ai_task = generate_ai_task(p["pathway"], p["sequence"])
    
    new_task = {"player_id": user_id, "task_text": ai_task, "status": "pending"}
    supabase.table("daily_tasks").insert(new_task).execute()
    
    bot.reply_to(message, f"🔮 **[GM Gemini ရဲ့ ယနေ့ Acting Task - Pathway: {p['pathway']}]**\n\n📌 {ai_task}\n\n*Acting လုပ်ဆောင်ပြီးပါက သက်သေတင်ရန် `/submit` ကို နှိပ်ပါ။*")


# 🔍 /submit Command
@bot.message_handler(commands=['submit'])
def submit_evidence_start(message):
    user_id = str(message.from_user.id)
    task_check = supabase.table("daily_tasks").select("*").eq("player_id", user_id).eq("status", "pending").execute()
    
    if not task_check.data:
        return bot.reply_to(message, "သင့်မှာ တင်စရာ လက်ရှိ Task မရှိသေးပါ။ `/task` ကို အရင်နှိပ်ပါ။")
    
    msg = bot.reply_to(message, "📸 သင့်ရဲ့ Acting သက်သေကို ပေးပို့ပါ (စာသား သို့မဟုတ် ဓာတ်ပုံ တင်နိုင်သည်)-")
    bot.register_next_step_handler(msg, process_evidence, task_check.data[0]['id'])


def process_evidence(message, task_id):
    user_id = str(message.from_user.id)
    username = message.from_user.username or "Unknown"
    
    if not ADMIN_CHAT_ID:
        return bot.reply_to(message, "❌ စနစ်ချို့ယွင်းနေပါသည်။ GM Chat ID ကို ရှာမတွေ့ပါ။")

    markup = types.InlineKeyboardMarkup(row_width=2)
    btn_approve = types.InlineKeyboardButton("✅ အောင်မြင်", callback_data=f"pass_{user_id}_{task_id}")
    btn_reject = types.InlineKeyboardButton("❌ ကျရှုံး", callback_data=f"fail_{user_id}_{task_id}")
    markup.add(btn_approve, btn_reject)
    
    supabase.table("daily_tasks").update({"status": "submitted"}).eq("id", task_id).execute()
    admin_msg = f"🔔 **[Task Submission]**\n👤 Player ID: `{user_id}`\n🌟 Username: @{username}\n\n"
    
    if message.content_type == 'text':
        admin_msg += f"📝 သက်သေစာသား:\n{message.text}"
        bot.send_message(ADMIN_CHAT_ID, admin_msg, reply_markup=markup, parse_mode="Markdown")
    elif message.content_type == 'photo':
        file_id = message.photo[-1].file_id
        admin_msg += "🖼️ (သက်သေ ဓာတ်ပုံကို အောက်တွင် ကြည့်ရှုပါ)"
        bot.send_photo(ADMIN_CHAT_ID, file_id, caption=admin_msg, reply_markup=markup, parse_mode="Markdown")
    else:
        bot.reply_to(message, "❌ စာသား သို့မဟုတ် ဓာတ်ပုံပဲ လက်ခံပါတယ်ဗျာ။ `/submit` ကို ပြန်နှိပ်ပါ။")
        return

    bot.reply_to(message, "✅ သက်သေကို Game Master ထံ ပို့လိုက်ပါပြီ။ စစ်ဆေးပြီးပါက ရလဒ် သိရပါလိမ့်မယ်။")


# 🎛️ Callback Query Handler (စီမံခန့်ခွဲမှုအားလုံး)
@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    data_parts = call.data.split("_")
    action = data_parts[0]
    
    # 🌟 ကစားသမားက Pathway ရွေးချယ်လိုက်သောအခါ
    if action == "pathway":
        chosen_pathway = data_parts[1]
        user_id = str(call.from_user.id)
        username = call.from_user.username or "Unknown"
        
        # ရွေးချယ်လိုက်တဲ့ Pathway အလိုက် သက်ဆိုင်ရာ Custom Stats ကို ဆွဲထုတ်ခြင်း
        stats = PATHWAYS_DATA[chosen_pathway]
        
        new_player = {
            "id": user_id,
            "username": username,
            "pathway": chosen_pathway,
            "sequence": 9,
            "hp": stats["hp"], "max_hp": stats["hp"],
            "mp": stats["mp"], "max_mp": stats["mp"],
            "atk": stats["atk"], "def": stats["def"], "agi": stats["agi"],
            "sanity": 100,
            "digestion_rate": 0,
            "pathway_status": {}
        }
        
        supabase.table("players").insert(new_player).execute()
        
        # ရွေးချယ်မှုအောင်မြင်ကြောင်း Status ပြန်ပြခြင်း
        success_text = f"🎉 **[ရွေးချယ်မှု အောင်မြင်သည်]**\n\n" \
                       f"🔮 လမ်းကြောင်း: **{chosen_pathway}**\n" \
                       f"📜 မျိုးနွယ်စု: {stats['desc']}\n" \
                       f"Sequence: 9 အဖြစ် စတင်ပါပြီ။\n\n" \
                       f"📊 **[Initial Custom Status]**\n" \
                       f"🩸 HP: {stats['hp']} | 🧪 MP: {stats['mp']}\n" \
                       f"⚔️ ATK: {stats['atk']} | 🛡️ DEF: {stats['def']} | ⚡ AGI: {stats['agi']}\n\n" \
                       f"Daily Task စတင်ရယူရန် `/task` ကို နှိပ်ပါဗျာ။"
                       
        bot.edit_message_text(text=success_text, chat_id=call.message.chat.id, message_id=call.message.message_id, parse_mode="Markdown")
        
    # ✅ GM က Approve ပေးသောအခါ
    elif action == "pass":
        player_id = data_parts[1]
        task_id = int(data_parts[2])
        
        supabase.table("daily_tasks").update({"status": "approved"}).eq("id", task_id).execute()
        
        p_data = supabase.table("players").select("digestion_rate").eq("id", player_id).execute()
        current_digestion = p_data.data[0]["digestion_rate"] + 10
        
        if current_digestion >= 100:
            current_digestion = 100
            bot.send_message(player_id, "🎉 သင့်ရဲ့ မျက်လှည့်ဆေးရည် ကြေညက်မှုနှုန်း 100% ပြည့်သွားပါပြီ။ နောက်တစ်ဆင့် တက်လှမ်းရန် Ritual ပြင်ဆင်ပါ!")
            
        supabase.table("players").update({"digestion_rate": current_digestion}).eq("id", player_id).execute()
        bot.send_message(player_id, f"✅ **[Task Approved]**\nGame Master က သင့်ရဲ့ Acting ကို အသိအမှတ်ပြုလိုက်ပြီ။\n🧪 မျိုချထားသော ဆေးရည်ကြေညက်မှု: +10% (စုစုပေါင်း: {current_digestion}%)")
        
        if call.message.photo:
            bot.edit_message_caption(caption=call.message.caption + "\n\n🟢 Verdict: APPROVED (အောင်မြင်)", chat_id=call.message.chat.id, message_id=call.message.message_id)
        else:
            bot.edit_message_text(text=call.message.text + "\n\n🟢 Verdict: APPROVED (အောင်မြင်)", chat_id=call.message.chat.id, message_id=call.message.message_id)
        
    # ❌ GM က Reject ပေးသောအခါ
    elif action == "fail":
        player_id = data_parts[1]
        task_id = int(data_parts[2])
        
        supabase.table("daily_tasks").update({"status": "rejected"}).eq("id", task_id).execute()
        bot.send_message(player_id, "❌ **[Task Rejected]**\nGame Master က သင့်ရဲ့ သက်သေကို မကျေနပ်ပါ။ Acting မအောင်မြင်ပါ။ မနက်ဖြန်မှ `/task` ပြန်တောင်းပါ။")
        
        if call.message.photo:
            bot.edit_message_caption(caption=call.message.caption + "\n\n🔴 Verdict: REJECTED (ကျရှုံး)", chat_id=call.message.chat.id, message_id=call.message.message_id)
        else:
            bot.edit_message_text(text=call.message.text + "\n\n🔴 Verdict: REJECTED (ကျရှုံး)", chat_id=call.message.chat.id, message_id=call.message.message_id)


if __name__ == "__main__":
    print("🎮 Lord of the Mysteries Bot စတင်လည်ပတ်နေပါပြီ (Cloud Mode)...")
    bot.infinity_polling()