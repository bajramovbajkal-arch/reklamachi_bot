import os
import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardRemove
from dotenv import load_dotenv

# Database functions
from database import init_db, save_user, update_subscription, is_registered, log_message, get_all_logs, approve_user, check_approval, get_unapproved_users, revoke_approval

# Load environment variables
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")
CHANNEL_1 = os.getenv("CHANNEL_1") # @ssaburov1
CHANNEL_2 = os.getenv("CHANNEL_2") # @durov
BOT_NAME = os.getenv("BOT_NAME")   # @mymanga_bot
PLASTIC_CARD = os.getenv("PLASTIC_CARD")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "@muxash277")

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize bot and dispatcher
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# States
class Registration(StatesGroup):
    waiting_for_name = State()
    waiting_for_phone = State()

class AdState(StatesGroup):
    main_menu = State()
    choosing_ad_type = State()
    confirm_ad = State()
    admin_auth = State()
    waiting_for_content = State()

# Keyboards
def get_registration_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Telefon nomerdi jiberiw", request_contact=True)],
            [KeyboardButton(text="Admin panel")]
        ],
        resize_keyboard=True
    )

def get_join_kb():
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="1-Bot (Manga)", url=f"https://t.me/{BOT_NAME.replace('@','')}")],
        [InlineKeyboardButton(text="2-Kanal (Saburov)", url=f"https://t.me/{CHANNEL_1.replace('@','')}")],
        [InlineKeyboardButton(text="3-Account (Durov)", url=f"https://t.me/durov")],
        [InlineKeyboardButton(text="Ag'za boldim ✅", callback_data="check_subs")]
    ])
    return kb

def get_main_menu_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Reklama beriw")],
            [KeyboardButton(text="Reklama jiberiw 📤")],
            [KeyboardButton(text="Admin panel")]
        ],
        resize_keyboard=True
    )

def get_ad_types_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Telegram bot reklama")],
            [KeyboardButton(text="Telegram kanal reklama")],
            [KeyboardButton(text="Telegram akkawaynt reklama")],
            [KeyboardButton(text="Artqa qaytiw")],
            [KeyboardButton(text="Admin panel")]
        ],
        resize_keyboard=True
    )

def get_confirm_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Awa, bermekshimen")],
            [KeyboardButton(text="Artqa qaytiw")],
            [KeyboardButton(text="Admin panel")]
        ],
        resize_keyboard=True
    )

def get_admin_menu_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Song'gi loglarni ko'riw", callback_data="view_logs")],
        [InlineKeyboardButton(text="Ruxsat Beriw Surawnomalari", callback_data="view_approvals")],
        [InlineKeyboardButton(text="Yabish", callback_data="close_admin")]
    ])

# Handlers
@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    log_message(message.from_user.id, message.from_user.username, "/start")
    user_name = message.from_user.first_name
    await message.answer(f"Assalawma alikum {user_name}!", reply_markup=ReplyKeyboardRemove())
    
    if not is_registered(message.from_user.id):
        await message.answer("Siz dizimnen otpegen ekansiz. Ism-familiyan'izdi jazin' (Misoli: Ivan Ivanov):")
        await state.set_state(Registration.waiting_for_name)
    else:
        await message.answer("Siz dizimnen otip bolgansiz.", reply_markup=get_main_menu_kb())

@dp.message(Registration.waiting_for_name)
async def process_name(message: types.Message, state: FSMContext):
    if message.text == "Admin panel":
        await admin_auth_prompt(message, state)
        return
    await state.update_data(full_name=message.text)
    await message.answer("Telefon nomerinisdi jiberin'. (Tómendegi tuymeni basip telefon nomerinisdi jiberiwge kelesis):", reply_markup=get_registration_kb())
    await state.set_state(Registration.waiting_for_phone)

@dp.message(Registration.waiting_for_phone, F.contact)
async def process_phone(message: types.Message, state: FSMContext):
    data = await state.get_data()
    save_user(message.from_user.id, data['full_name'], message.contact.phone_number)
    await message.answer("Dizimnen otu' tabisli boldi! Endi kelesi kanallarga ag'za bolin':", reply_markup=get_join_kb())
    await state.clear()

@dp.message(Registration.waiting_for_phone, F.text == "Admin panel")
async def process_phone_admin(message: types.Message, state: FSMContext):
    await admin_auth_prompt(message, state)

@dp.callback_query(F.data == "check_subs")
async def process_check_subs(callback: types.CallbackQuery):
    is_joined = True # Mocking membership success for demo
    if is_joined:
        update_subscription(callback.from_user.id, True)
        await callback.message.delete()
        await bot.send_message(callback.from_user.id, "Tabrisli ag'za boldin'iz! Tómendegi menyudan paydalansan'iz boladi:", reply_markup=get_main_menu_kb())
    else:
        await callback.answer("Siz ele ag'za bolmagansiz!", show_alert=True)

@dp.message(F.text == "Reklama beriw")
async def show_ad_menu(message: types.Message, state: FSMContext):
    log_message(message.from_user.id, message.from_user.username, "Reklama beriw")
    await message.answer("Reklama tu'rini tanlan':", reply_markup=get_ad_types_kb())

@dp.message(F.text == "Reklama jiberiw 📤")
async def check_user_approval(message: types.Message, state: FSMContext):
    if check_approval(message.from_user.id):
        await message.answer("Sizge ruxsat berilgen! ✅ Endi reklama postin'izdi (tekst yamasa su'wret) jiberin', biz onı kanallarga shig'aramiz:")
        await state.set_state(AdState.waiting_for_content)
    else:
        await message.answer("Sizge ele ruxsat berilmedi. ⏳ Birinshi to'lem chekin jibering' ham admin ruxsat beruin kutin'.")

@dp.message(AdState.waiting_for_content)
async def handle_ad_content(message: types.Message, state: FSMContext):
    if message.text == "Admin panel":
        await admin_auth_prompt(message, state)
        return
    await message.answer("Reklama postin'iz qabillandi! ✅ Administratsiya tez arada onı kanallarga jaylastiradi.")
    await bot.send_message(ADMIN_ID, f"📢 JANA REKLAMA POSTI (One-time Approved User @{message.from_user.username}):")
    await message.copy_to(ADMIN_ID)
    
    # Revoke approval after one send
    revoke_approval(message.from_user.id)
    await bot.send_message(message.from_user.id, "Sizdiń bir mártelik ruxsatıńız isletildi. ✅ Jańadan reklama beriw ushın jańadan ruxsat alıwıńız kerek.")
    await state.clear()

@dp.message(F.text.in_(["Telegram bot reklama", "Telegram kanal reklama", "Telegram akkawaynt reklama"]))
async def ask_confirm_ad(message: types.Message, state: FSMContext):
    ad_type = message.text
    await state.update_data(current_ad_type=ad_type)
    await message.answer(f"Siz {ad_type} bermekshisiz be?", reply_markup=get_confirm_kb())

@dp.message(F.text == "Awa, bermekshimen")
async def process_confirm_ad(message: types.Message, state: FSMContext):
    data = await state.get_data()
    ad_type = data.get("current_ad_type", "Reklama")
    log_message(message.from_user.id, message.from_user.username, f"Confirmed: {ad_type}")
    
    response = (
        f"Siz {ad_type} bermekshiekansiz.\n"
        f"Siz reklama berish uchun usina plastik raqamga: {PLASTIC_CARD} 100ming som tashlashingiz kerak.\n"
        f"To'lem chekin (screenshot) mana bu silkaga jibering: {ADMIN_USERNAME}\n"
        "Admin ruxsat bergennen keyin sizge 'Reklama jiberiw' bo'limi ashiladi."
    )
    await message.answer(response, reply_markup=get_main_menu_kb())

    try:
        admin_notif = (
            f"🔔 JANA REKLAMA SURAWNAMASI!\n"
            f"🆔 User ID: {message.from_user.id}\n"
            f"👤 Username: @{message.from_user.username}\n"
            f"📌 Reklama turi: {ad_type}\n\n"
            f"Ruxsat beriw ushin Admin panelge kirin'."
        )
        await bot.send_message(chat_id=ADMIN_ID, text=admin_notif)
    except Exception as e:
        logger.error(f"Admin xabar jiberiwde qatelik: {e}")

@dp.message(F.text == "Admin panel")
async def admin_auth_prompt(message: types.Message, state: FSMContext):
    await message.answer("Admin parolini kiritiń:")
    await state.set_state(AdState.admin_auth)

@dp.message(AdState.admin_auth)
async def check_admin_password(message: types.Message, state: FSMContext):
    if message.text == ADMIN_PASSWORD:
        await message.answer("Siz admin panelge kirdin'iz! ✅ Tómendegi menyudan paydalanın':", reply_markup=get_admin_menu_kb())
    else:
        await message.answer("Parol qate! Artqa qaytamiz.", reply_markup=get_main_menu_kb())
    await state.clear()

@dp.callback_query(F.data == "view_logs")
async def process_view_logs(callback: types.CallbackQuery):
    logs = get_all_logs()
    response = "Song'gi paydalaniwshi loglar:\n"
    for log in logs[:10]:
        response += f"🆔 {log[1]} (@{log[2]}): {log[3]} [{log[4]}]\n"
    await callback.message.edit_text(response, reply_markup=get_admin_menu_kb())

@dp.callback_query(F.data == "view_approvals")
async def process_view_approvals(callback: types.CallbackQuery):
    unapproved = get_unapproved_users()
    if not unapproved:
        await callback.message.edit_text("Hozirsha taziylanmag'an (ruxsat kùtken) paydalanishilar joq.", reply_markup=get_admin_menu_kb())
        return
    
    response = "Ruxsat kùtken paydalanishilar:\n"
    kb = []
    for user in unapproved:
        user_id, full_name = user
        response += f"👤 {full_name} (ID: {user_id})\n"
        kb.append([InlineKeyboardButton(text=f"Ruxsat beriw: {full_name}", callback_data=f"approve_{user_id}")])
    
    kb.append([InlineKeyboardButton(text="Artqa", callback_data="back_admin")])
    await callback.message.edit_text(response, reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))

@dp.callback_query(F.data.startswith("approve_"))
async def process_approve_button(callback: types.CallbackQuery):
    user_id = int(callback.data.split("_")[1])
    approve_user(user_id)
    await callback.answer(f"User {user_id} ruxsat berildi! ✅", show_alert=True)
    await bot.send_message(user_id, "Sizge reklama beriw ushin ruxsat berildi! 🎉 'Reklama jiberiw 📤' tuymesin basip reklaman'izdı jiberin'.")
    await process_view_approvals(callback)

@dp.callback_query(F.data == "back_admin")
async def process_back_admin(callback: types.CallbackQuery):
    await callback.message.edit_text("Admin panel baslı menyusı:", reply_markup=get_admin_menu_kb())

@dp.callback_query(F.data == "close_admin")
async def process_close_admin(callback: types.CallbackQuery):
    await callback.message.delete()

@dp.message(F.text == "Artqa qaytiw")
async def go_back(message: types.Message):
    await message.answer("Asosiy menyu:", reply_markup=get_main_menu_kb())

async def main():
    init_db()
    print("Bot is starting...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
