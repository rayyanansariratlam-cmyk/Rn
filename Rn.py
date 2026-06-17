import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

# --- CONFIGURATION ---
BOT_TOKEN = '8887346898:AAEYlqMssdZg_wi_MXTE-c3KwKqienX7Ba8'  # BotFather se mila token dalein
ADMIN_ID = 8170952537              # Apni numeric Telegram ID dalein (bina quotes ke)
REQUIRED_CHANNEL = '@Rayyan_Hacks' # Mandatory channel username (with @)
CHANNEL_LINK = 'https://t.me/Rayyan_Hacks' # Channel ka link
REFERRAL_BONUS = 5.0              # Har referral par milne wale INR
MIN_WITHDRAW = 50.0               # Minimum withdrawal limit
# ---------------------

bot = telebot.TeleBot(BOT_TOKEN)

# Temporary Data Storage (In-Memory)
users_db = {} 
# Format: { user_id: { 'balance': 0.0, 'referred_by': None, 'referred_count': 0, 'joined': False } }

# Helper: User initialize karne ke liye
def init_user(user_id):
    if user_id not in users_db:
        users_db[user_id] = {
            'balance': 0.0,
            'referred_by': None,
            'referred_count': 0,
            'joined': False
        }

# Helper: Channel Join Status Check karne ke liye
def check_joined(user_id):
    try:
        member = bot.get_chat_member(REQUIRED_CHANNEL, user_id)
        if member.status in ['member', 'administrator', 'creator']:
            return True
        return False
    except Exception:
        # Agar bot channel me admin nahi hai to yeh hamesha False dega
        return False

# --- KEYBOARDS ---
def get_main_keyboard():
    markup = ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    btn_profile = KeyboardButton('👤 Profile')
    btn_balance = KeyboardButton('💰 Balance')
    btn_referral = KeyboardButton('🔗 Referral')
    btn_withdraw = KeyboardButton('💵 Withdraw')
    markup.add(btn_profile, btn_balance, btn_referral, btn_withdraw)
    return markup

def get_join_keyboard():
    markup = InlineKeyboardMarkup()
    btn_link = InlineKeyboardButton("📢 Join Channel", url=CHANNEL_LINK)
    btn_check = InlineKeyboardButton("✅ Joined (Check)", callback_data="check_join")
    markup.add(btn_link)
    markup.add(btn_check)
    return markup

# --- COMMANDS ---

# /start Command
@bot.message_handler(commands=['start'])
def start_cmd(message):
    user_id = message.from_user.id
    init_user(user_id)
    
    # Referral system check (/start REF_USER_ID)
    args = message.text.split()
    if len(args) > 1 and users_db[user_id]['referred_by'] is None:
        try:
            referrer_id = int(args[1])
            if referrer_id != user_id and referrer_id in users_db:
                users_db[user_id]['referred_by'] = referrer_id
        except ValueError:
            pass

    # Force Join Check
    if check_joined(user_id):
        users_db[user_id]['joined'] = True
        # Agar referral valid tha aur pehle join nahi kiya tha
        if users_db[user_id]['referred_by']:
            ref_id = users_db[user_id]['referred_by']
            users_db[ref_id]['balance'] += REFERRAL_BONUS
            users_db[ref_id]['referred_count'] += 1
            bot.send_message(ref_id, f"🎉 Naye user ne join kiya! Aapko ₹{REFERRAL_BONUS} mil gaye.")
            users_db[user_id]['referred_by'] = "DONE" # Bonus ek hi baar mile
            
        bot.send_message(user_id, "👋 Welcome back! Niche diye buttons ka use karein:", reply_markup=get_main_keyboard())
    else:
        bot.send_message(user_id, f"⚠️ Give-away me participate karne ke liye pehle hamare channel ko join karein!", reply_markup=get_join_keyboard())

# Inline Button Callback (Check Join Button)
@bot.callback_query_handler(func=lambda call: call.data == "check_join")
def callback_check_join(call):
    user_id = call.from_user.id
    init_user(user_id)
    
    if check_joined(user_id):
        bot.answer_callback_query(call.id, "✅ Thank you! Aapne successfully join kar liya hai.")
        users_db[user_id]['joined'] = True
        
        # Referral bonus logic trigger on successful check
        if users_db[user_id]['referred_by'] and users_db[user_id]['referred_by'] != "DONE":
            ref_id = users_db[user_id]['referred_by']
            if ref_id in users_db:
                users_db[ref_id]['balance'] += REFERRAL_BONUS
                users_db[ref_id]['referred_count'] += 1
                bot.send_message(ref_id, f"🎉 Aapke referral ne channel join kar liya! Aapko ₹{REFERRAL_BONUS} mil gaye.")
            users_db[user_id]['referred_by'] = "DONE"

        bot.send_message(user_id, "🎉 Aapka verification safal raha! Main menu:", reply_markup=get_main_keyboard())
    else:
        bot.answer_callback_query(call.id, "❌ Aapne abhi tak channel join nahi kiya hai!", show_alert=True)

# --- MAIN BUTTONS TEXT HANDLERS ---

@bot.message_handler(func=lambda message: True)
def handle_buttons(message):
    user_id = message.from_user.id
    init_user(user_id)
    
    # Har action se pehle mandatory check
    if not check_joined(user_id):
        bot.send_message(user_id, "⚠️ Apne hamara channel chhod diya hai. Kripya fir se join karein:", reply_markup=get_join_keyboard())
        return

    text = message.text

    if text == '👤 Profile':
        name = message.from_user.first_name
        ref_count = users_db[user_id]['referred_count']
        profile_text = (f"👤 *Aapki Profile*\n\n"
                        f"📝 Naam: {name}\n"
                        f"🆔 ID: `{user_id}`\n"
                        f"👥 Total Referrals: {ref_count}")
        bot.send_message(user_id, profile_text, parse_mode='Markdown')

    elif text == '💰 Balance':
        bal = users_db[user_id]['balance']
        bot.send_message(user_id, f"💰 *Aapka Balance:* ₹{bal:.2f} INR", parse_mode='Markdown')

    elif text == '🔗 Referral':
        bot_info = bot.get_me()
        ref_link = f"https://t.me/{bot_info.username}?start={user_id}"
        ref_text = (f"🔗 *Referral Link*\n\n"
                    f"Apne dosto ko invite karein aur kamayein ₹{REFERRAL_BONUS} per referral!\n\n"
                    f"🔗 Link: {ref_link}")
        bot.send_message(user_id, ref_text, parse_mode='Markdown')

    elif text == '💵 Withdraw':
        bal = users_db[user_id]['balance']
        if bal >= MIN_WITHDRAW:
            # Simple withdrawal request system
            bot.send_message(user_id, f"💵 Aapka balance ₹{bal} hai. Withdraw karne ke liye admin ko contact karein ya apna UPI share karein.\n\n_(Note: Isko automatic karne ke liye API chahiye hoti hai)_")
            # Admin ko alert bhejna
            bot.send_message(ADMIN_ID, f"🔔 *Withdraw Request!*\nUser: `{user_id}`\nBalance: ₹{bal}", parse_mode='Markdown')
        else:
            bot.send_message(user_id, f"❌ Minimum withdrawal limit ₹{MIN_WITHDRAW} INR hai. Aapka current balance ₹{bal} hai.")

    # --- ADMIN PANEL SYSTEM ---
    elif text == '/admin':
        if user_id == ADMIN_ID:
            total_users = len(users_db)
            admin_text = (f"⚡ *Admin Panel*\n\n"
                          f"📊 Total Users in Bot: {total_users}\n"
                          f"📢 Broadcast karne ke liye use karein: `/broadcast [message]`")
            bot.send_message(user_id, admin_text, parse_mode='Markdown')
        else:
            bot.send_message(user_id, "❌ Aap is bot ke admin nahi hain.")

    # Admin Broadcast Feature
    elif text.startswith('/broadcast '):
        if user_id == ADMIN_ID:
            broadcast_msg = text.replace('/broadcast ', '')
            success = 0
            for u_id in users_db.keys():
                try:
                    bot.send_message(u_id, f"📢 *Important Announcement:*\n\n{broadcast_msg}", parse_mode='Markdown')
                    success += 1
                except Exception:
                    pass
            bot.send_message(ADMIN_ID, f"✅ Broadcast done! {success} users tak message pahucha.")

# Bot Start Polling
print("Giveaway Bot fully loaded and running...")
bot.infinity_polling()
