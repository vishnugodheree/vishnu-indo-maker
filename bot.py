import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.storage.memory import MemoryStorage

# ⚙️ बेसिक कॉन्फ़िगरेशन (यहाँ अपना टोकन और एडमिन आईडी डालें)
API_TOKEN = '8760120159:AAHfbPBmM05lOiMCvLKXxdRPsBxT41RJ9CI'  # BotFather वाला टोकन
ADMIN_ID = 8634087332               # अपनी असली Telegram ID यहाँ डालें
ADMIN_USERNAME = '@VISHNU_H4RE' # अपना टेलीग्राम यूजरनेम बिना @ के (जैसे: chandan_here)
CHANNEL_USERNAME = '@VISHNU_IG_UPDATES'

bot = Bot(token=API_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# 📊 डेटाबेस (मेमोरी स्टोरेज)
user_balances = {}       # {user_id: balance}
user_access_plans = {}   # {user_id: plan_name}

# 🏷️ डायनेमिक प्राइस लिस्ट (जिसे एडमिन /setprice से कभी भी बदल सकता है)
bot_prices = {
    "1_hour": 20.0,
    "5_hour": 50.0,
    "1_day": 180.0,
    "2_day": 300.0,
    "7_day": 700.0,
    "14_day": 1200.0,
    "1_month": 2000.0,
    "2_month": 3500.0,
    "per_account": 5.0
}

# ==========================================
# 🛠️ एडमिन कमांड्स
# ==========================================

@dp.message(Command("admin"))
async def admin_panel(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return
    
    text = (
        "🛠️ **VISHNU INDO MAKER - Admin Control Panel**\n\n"
        "📌 **वर्तमान प्लान्स और कीमतें:**\n"
        f"• 1 घंटा: ₹{bot_prices['1_hour']}\n"
        f"• 5 घंटा: ₹{bot_prices['5_hour']}\n"
        f"• 1 दिन: ₹{bot_prices['1_day']}\n"
        f"• 2 दिन: ₹{bot_prices['2_day']}\n"
        f"• 7 दिन: ₹{bot_prices['7_day']}\n"
        f"• 14 दिन: ₹{bot_prices['1_day']}\n"
        f"• 1 महीना: ₹{bot_prices['1_month']}\n"
        f"• 2 महीना: ₹{bot_prices['2_month']}\n\n"
        "⚙️ **कमांड्स:**\n"
        "1️⃣ प्लान सेट करने के लिए:\n`/setprice [plan_key] [amount]`\n"
        "*(प्लान की की: 1_hour, 5_hour, 1_day, 2_day, 7_day, 14_day, 1_month, 2_month)*\n\n"
        "2️⃣ यूजर को एक्सेस/बैलेंस देने के लिए:\n`/addbalance [User_ID] [Amount]`"
    )
    await message.answer(text, parse_mode="Markdown")

@dp.message(Command("setprice"))
async def set_price_cmd(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return
    
    args = message.text.split()
    if len(args) == 3:
        plan_key = args[1].lower()
        if plan_key in bot_prices:
            try:
                new_val = float(args[2])
                bot_prices[plan_key] = new_val
                await message.answer(f"✅ प्लान `{plan_key}` की नई कीमत **₹{new_val}** सेट हो गई है।", parse_mode="Markdown")
            except ValueError:
                await message.answer("❌ कृपया कीमत में सही अंक लिखें।")
        else:
            await message.answer("❌ गलत प्लान की की (Key)! सही की दें: 1_hour, 1_day, 1_month आदि।")
    else:
            await message.answer("❌ सही फॉर्मेट: `/setprice 1_day 200`", parse_mode="Markdown")

@dp.message(Command("addbalance"))
async def add_balance_cmd(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return
    
    args = message.text.split()
    if len(args) == 3:
        target_user = int(args[1])
        amount = float(args[2])
        user_balances[target_user] = user_balances.get(target_user, 0.0) + amount
        await message.answer(f"✅ User `{target_user}` के खाते में ₹{amount} जोड़ दिए गए हैं।", parse_mode="Markdown")
        
        try:
            await bot.send_message(target_user, f"🎉 आपका पेमेंट वेरीफाई हो गया है और आपके बोट में **₹{amount}** ऐड कर दिए गए हैं! अब आप अकाउंट बना सकते हैं।")
        except Exception:
            pass
    else:
        await message.answer("❌ सही फॉर्मेट: `/addbalance [User_ID] [Amount]`")

# ==========================================
# 👤 यूजर बोट फीचर्स
# ==========================================

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    user_id = message.from_user.id
    if user_id not in user_balances:
        user_balances[user_id] = 0.0

    keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="📋 सभी प्लान्स और प्राइस लिस्ट", callback_data="price_list")],
        [types.InlineKeyboardButton(text="🚀 Insta Account बनाएं", callback_data="create_insta")],
        [types.InlineKeyboardButton(text="💳 मेरी जानकारी & ID", callback_data="wallet")],
        [types.InlineKeyboardButton(text="👨‍💻 एक्सेस लेने के लिए एडमिन से संपर्क करें", url=f"https://t.me/{ADMIN_USERNAME}")]
    ])
    
    await message.answer(
        "👋 **VISHNU INDO MAKER Bot में आपका स्वागत है!**\n\n"
        "यहाँ से आप ऑटोमैटिक इंस्टाग्राम अकाउंट्स बना सकते हैं।\n"
        "एक्सेस खरीदने के लिए पहले प्राइस लिस्ट देखें और एडमिन को डीएम करें। 👇",
        reply_markup=keyboard,
        parse_mode="Markdown"
    )

@dp.callback_query(F.data == "price_list")
async def show_price_list(callback: types.CallbackQuery):
    text = (
        "📋 **VISHNU INDO MAKER - Complete Price List**\n\n"
        f"⏱️ **1 घंटा एक्सेस:** ₹{bot_prices['1_hour']}\n"
        f"⏱️ **5 घंटा एक्सेस:** ₹{bot_prices['5_hour']}\n"
        f"📅 **1 दिन (24 घंटे):** ₹{bot_prices['1_day']}\n"
        f"📅 **2 दिन एक्सेस:** ₹{bot_prices['2_day']}\n"
        f"📅 **7 दिन एक्सेस:** ₹{bot_prices['7_day']}\n"
        f"📅 **14 दिन एक्सेस:** ₹{bot_prices['14_day']}\n"
        f"📦 **1 महीना एक्सेस:** ₹{bot_prices['1_month']}\n"
        f"📦 **2 महीना एक्सेस:** ₹{bot_prices['2_month']}\n"
        f"🔹 **प्रति अकाउंट (Single):** ₹{bot_prices['per_account']}\n\n"
        f"💡 **खरीदने का तरीका:**\n"
        f"एडमिन को पेमेंट करें और अपनी Telegram ID भेजें: @{ADMIN_USERNAME}"
    )
    await callback.message.answer(text, parse_mode="Markdown")
    await callback.answer()

@dp.callback_query(F.data == "wallet")
async def show_wallet(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    balance = user_balances.get(user_id, 0.0)
    await callback.message.answer(
        f"💳 आपका बोट बैलेंस: **₹{balance}**\n\n"
        f"🆔 **आपकी Telegram ID:** `{user_id}`\n"
        "*(पेमेंट करने के बाद अपनी यह ID एडमिन को भेजें)*",
        parse_mode="Markdown"
    )
    await callback.answer()

@dp.callback_query(F.data == "create_insta")
async def create_insta_callback(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    balance = user_balances.get(user_id, 0.0)
    
    if balance < bot_prices['per_account']:
        await callback.message.answer(
            f"⚠️ आपके पास पर्याप्त बैलेंस या एक्टिव प्लान नहीं है!\n\n"
            f"एक्सेस लेने के लिए एडमिन से संपर्क करें: @{ADMIN_USERNAME}",
            parse_mode="Markdown"
        )
    else:
        await callback.message.answer("✉️ कृपया वह **Email ID** दर्ज करें जिससे इंस्टाग्राम अकाउंट बनाना है:")
    await callback.answer()

async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
