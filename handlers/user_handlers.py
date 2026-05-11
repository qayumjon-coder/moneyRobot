"""
Foydalanuvchi menyu handlerlari - FSM bilan ishlash
"""
from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from database import db
from config import REFERRAL_BONUS, MIN_WITHDRAW, ADMIN_IDS
from utils.helper import create_referral_link, format_money, format_date
from states import UserStates, AdminStates
from keyboards.user_keyboards import (
    main_menu_keyboard, referral_menu_keyboard, 
    withdraw_menu_keyboard, promo_code_keyboard,
    confirm_withdraw_keyboard, back_main_menu_keyboard, contact_keyboard
)
from keyboards.user_keyboards import (
    admin_menu_keyboard, user_management_keyboard,
    balance_management_keyboard, channel_management_keyboard,
    admin_management_keyboard, back_main_menu_keyboard, admin_control_keyboard
)

router = Router()


async def check_and_ask_phone(message: Message, user_id: int) -> bool:
    """Telefon raqamni tekshirish, agar yo'q bo'lsa so'rash. True qaytarsa davom etish mumkin"""
    user = db.get_user(user_id)
    
    if not user or not user.get('phone'):
        await message.answer(
            "📱 Iltimos, dastlab telefon raqamingizni ulashing:",
            reply_markup=contact_keyboard()
        )
        return False
    
    return True

# =================== ADMIN MENU ===================

@router.message(F.text == "📊 Statistika")
async def statistics_handler(message: Message):
    """Statistika ko'rsatish"""
    user_id = message.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await message.answer("❌ Sizda huquq yo'q!")
        return
    
    stats = db.get_statistics()
    
    stats_text = f"""
📊 <b>Bot Statistikasi</b>

👥 Jami foydalanuvchilar: {stats['total_users']}
✅ Aktiv foydalanuvchilar: {stats['active_users']}
👁️ Blok qilinganlar: {stats['total_users'] - stats['active_users']}

📈 Umumiy referrallar: {stats['total_referrals']}
💰 Umumiy ishlangan: {format_money(stats['total_earned'])}
"""
    
    await message.answer(stats_text, reply_markup=admin_menu_keyboard())


@router.message(F.text == "🛂Boshqarish")
async def admin_control_handler(message: Message):
    """Admin boshqaruv menyusi"""
    user_id = message.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await message.answer("❌ Sizda huquq yo'q!")
        return
    
    await message.answer(
        "🛂 <b>Boshqaruv Menyusi</b>",
        reply_markup=admin_control_keyboard()
    )

@router.message(F.text == "👥 Foydalanuvchilar")
async def users_management_handler(message: Message):
    """Foydalanuvchilar boshqaruvi"""
    user_id = message.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await message.answer("❌ Sizda huquq yo'q!")
        return
    
    await message.answer(
        "👥 <b>Foydalanuvchilar Boshqaruvi</b>",
        reply_markup=user_management_keyboard()
    )


@router.message(F.text == "💰 Balans")
async def balance_management_handler(message: Message):
    """Balans boshqaruvi"""
    user_id = message.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await message.answer("❌ Sizda huquq yo'q!")
        return
    
    await message.answer(
        "💰 <b>Balans Boshqaruvi</b>",
        reply_markup=balance_management_keyboard()
    )


@router.message(F.text == "📢 Broadcast")
async def broadcast_handler(message: Message, state: FSMContext):
    """Broadcast (barcha userlarga xabar) - state o'rnatish"""
    user_id = message.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await message.answer("❌ Sizda huquq yo'q!")
        return
    
    await state.set_state(AdminStates.waiting_for_broadcast)
    await message.answer(
        "📢 <b>Broadcast Xabari</b>\n\n"
        "Barcha userlarga yuborilacak xabarni kiriting:\n\n"
        "<i>Namuna: Assalamu alaykum! Yangi xususiyat qo'shildi!</i>"
    )


@router.message(F.text == "🛠 Kanallar")
async def channels_management_handler(message: Message):
    """Kanal boshqaruvi"""
    user_id = message.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await message.answer("❌ Sizda huquq yo'q!")
        return
    
    await message.answer(
        "🛠 <b>Kanal Boshqaruvi</b>",
        reply_markup=channel_management_keyboard()
    )


@router.message(F.text == "👑 Admin boshqaruvi")
async def admin_management_handler(message: Message):
    """Admin boshqaruvi"""
    user_id = message.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await message.answer("❌ Sizda huquq yo'q!")
        return
    
    await message.answer(
        "👑 <b>Admin Boshqaruvi</b>",
        reply_markup=admin_management_keyboard()
    )


@router.message(F.text == "🚪 Chiqish")
async def exit_admin_handler(message: Message):
    """Admin paneldan chiqish"""
    await message.answer(
        "👋 Admin paneldan chiqdingiz.",
        reply_markup=admin_menu_keyboard()
    )


# =================== CALLBACK HANDLERS ===================

@router.callback_query(F.data == "list_users")
async def list_users_callback(callback: CallbackQuery, state: FSMContext):
    """Foydalanuvchilar ro'yxatini ko'rsatish yoki qidirish"""
    user_id = callback.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await callback.answer("❌ Sizda huquq yo'q!", show_alert=True)
        return
    
    users = db.get_all_users()
    
    if not users:
        await callback.answer("Foydalanuvchilar yo'q!", show_alert=True)
        return
    
    users_text = "👥 <b>Foydalanuvchilar Ro'yxati</b>\n\n"
    for user in users[:50]:  # Birinchi 50 ta
        users_text += f"🆔 {user['user_id']} | @{user['username']} | {format_money(user['balance'])}\n"
    
    if len(users) > 50:
        users_text += f"\n... va yana {len(users) - 50} ta"
    
    users_text += "\n\n💡 <b>User qidirish uchun ID'sini kiriting!</b>"
    
    await state.set_state(AdminStates.waiting_for_search_user)
    await callback.message.edit_text(users_text, reply_markup=user_management_keyboard())
    await callback.answer()


@router.callback_query(F.data == "search_user")
async def search_user_callback(callback: CallbackQuery, state: FSMContext):
    """User qidirish - state o'rnatish"""
    user_id = callback.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await callback.answer("❌ Sizda huquq yo'q!", show_alert=True)
        return
    
    await state.set_state(AdminStates.waiting_for_search_user)
    await callback.message.edit_text(
        "🔍 <b>User Qidirish</b>\n\n"
        "User ID'sini kiriting:"
    )
    await callback.answer()


@router.callback_query(F.data == "add_admin")
async def add_admin_callback(callback: CallbackQuery, state: FSMContext):
    """Admin qo'shish - state o'rnatish"""
    user_id = callback.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await callback.answer("❌ Sizda huquq yo'q!", show_alert=True)
        return
    
    await state.set_state(AdminStates.waiting_for_admin_id)
    await callback.message.edit_text(
        "👑 <b>Admin Qo'shish</b>\n\n"
        "Yangi admin ning user ID'sini kiriting:"
    )
    await callback.answer()


@router.callback_query(F.data == "list_admins")
async def list_admins_callback(callback: CallbackQuery):
    """Admin ro'yxati"""
    admins = db.get_all_admins()
    admins.extend(ADMIN_IDS)
    admins = list(set(admins))  # Duplicate o'chirish
    
    admins_text = "👑 <b>Admin Ro'yxati</b>\n\n"
    for admin_id in admins:
        admins_text += f"🆔 {admin_id}\n"
    
    await callback.message.edit_text(admins_text, reply_markup=admin_management_keyboard())
    await callback.answer()


@router.callback_query(F.data == "admin_add_balance")
async def admin_add_balance_callback(callback: CallbackQuery, state: FSMContext):
    """Admin - balansga qo'shish - state o'rnatish"""
    user_id = callback.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await callback.answer("❌ Sizda huquq yo'q!", show_alert=True)
        return
    
    await state.set_state(AdminStates.waiting_for_user_balance)
    await callback.message.edit_text(
        "💰 <b>Balansga Pul Qo'shish</b>\n\n"
        "<b>Qadamni 1:</b> User ID'sini kiriting"
    )
    await callback.answer()


@router.callback_query(F.data == "admin_remove_balance")
async def admin_withdraw_balance_callback(callback: CallbackQuery, state: FSMContext):
    """Admin - balansdan pul ayirish - state o'rnatish"""
    user_id = callback.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await callback.answer("❌ Sizda huquq yo'q!", show_alert=True)
        return
    
    await state.set_state(AdminStates.waiting_for_withdraw_user)
    await callback.message.edit_text(
        "💸 <b>Balansdan Pul Ayirish</b>\n\n"
        "<b>Qadamni 1:</b> User ID'sini kiriting"
    )
    await callback.answer()


@router.callback_query(F.data == "block_user_admin")
async def block_user_callback(callback: CallbackQuery, state: FSMContext):
    """User bloklash - state o'rnatish"""
    user_id = callback.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await callback.answer("❌ Sizda huquq yo'q!", show_alert=True)
        return
    
    await state.set_state(AdminStates.waiting_for_block_user)
    await callback.message.edit_text(
        "🚫 <b>Foydalanuvchini Bloklash</b>\n\n"
        "Bloklash uchun User ID'sini kiriting:"
    )
    await callback.answer()


@router.callback_query(F.data == "unblock_user_admin")
async def unblock_user_callback(callback: CallbackQuery, state: FSMContext):
    """User blockdan chiqarish - state o'rnatish"""
    user_id = callback.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await callback.answer("❌ Sizda huquq yo'q!", show_alert=True)
        return
    
    await state.set_state(AdminStates.waiting_for_unblock_user)
    await callback.message.edit_text(
        "✅ <b>Foydalanuvchini Blockdan Chiqarish</b>\n\n"
        "Blockdan chiqarish uchun User ID'sini kiriting:"
    )
    await callback.answer()


@router.callback_query(F.data == "admin_back")
async def admin_back_callback(callback: CallbackQuery):
    """Admin menyuga qaytish"""
    await callback.message.edit_text(
        "👑 <b>Admin Panelga xush kelibsiz!</b>",
        reply_markup=admin_menu_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "add_channel")
async def add_channel_callback(callback: CallbackQuery, state: FSMContext):
    """Kanal qo'shish - state o'rnatish"""
    user_id = callback.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await callback.answer("❌ Sizda huquq yo'q!", show_alert=True)
        return
    
    await state.set_state(AdminStates.waiting_for_channel_id)
    await callback.message.edit_text(
        "➕ <b>Kanal Qo'shish</b>\n\n"
        "<b>Qadamni 1:</b> Kanal ID'sini kiriting (-1001234567890 kabi)"
    )
    await callback.answer()


@router.callback_query(F.data == "list_channels")
async def list_channels_callback(callback: CallbackQuery):
    """Kanallar ro'yxati"""
    channels = db.get_all_channels()
    
    if not channels:
        text = "📭 <b>Kanallar yo'q</b>"
    else:
        text = "📋 <b>Obuna Kanallari</b>\n\n"
        for ch in channels:
            text += f"🔗 {ch['channel_name']} (ID: {ch['channel_id']})\n"
    
    await callback.message.edit_text(text, reply_markup=channel_management_keyboard())
    await callback.answer()




# =================== TEXT HANDLERS ===================

@router.message(F.text == "💰 Pul ishlash")
async def earn_money_handler(message: Message):
    """Pul ishlash bo'limi"""
    await message.answer(
        "💰 <b>Pul ishlash</b>\n\n"
        "Referral tizimi orqali pul ishlang!",
        reply_markup=referral_menu_keyboard()
    )


@router.message(F.text == "👤 Profil")
async def profile_handler(message: Message):
    """Profil ko'rsatish"""
    user_id = message.from_user.id
    user = db.get_user(user_id)
    ref_count = db.get_referral_count(user_id)
    
    profile_text = f"""
👤 <b>Mening Profilm</b>

🆔 User ID: <code>{user_id}</code>
📱 Username: @{user['username']}
💰 Balans: {format_money(user['balance'])}
👥 Referrallar: {ref_count}
📅 A'zolik: {format_date(user['created_at'])}
"""
    
    await message.answer(profile_text, reply_markup=back_main_menu_keyboard())


@router.message(F.text == "💳 Pul yechish")
async def withdraw_handler(message: Message):
    """Pul yechish"""
    user_id = message.from_user.id
    
    # Telefon raqamini tekshirish
    if not await check_and_ask_phone(message, user_id):
        return
    
    balance = db.get_balance(user_id)
    
    withdraw_text = f"""
💳 <b>Pul Yechish</b>

💰 Mavjud balans: {format_money(balance)}
📊 Minimal miqdor: {format_money(MIN_WITHDRAW)}

{"" if balance >= MIN_WITHDRAW else "⚠️ Yetarli balans yo'q!"}
"""
    
    await message.answer(withdraw_text, reply_markup=withdraw_menu_keyboard())


@router.message(F.text == "📢 To'lovlar kanali")
async def payments_channel_handler(message: Message):
    """To'lovlar kanali"""
    await message.answer(
        "📢 <b>To'lovlar Kanali</b>\n\n"
        "Har qanday to'lov savollaringiz uchun kanalni ko'ring:\n"
        "@paytocity",
        reply_markup=back_main_menu_keyboard()
    )


@router.message(F.text == "ℹ️ Biz haqimizda")
async def about_handler(message: Message):
    """Bot haqida"""
    await message.answer(
        "ℹ️ <b>Biz Haqimizda</b>\n\n"
        "Bu bot sizga Telegram orqali pul ishlash imkoniyatini beradi.\n\n"
        "✨ Referal tizimi\n"
        "🎁 Promokodlar\n"
        "💰 Oson pul yechish\n\n"
        "Savollar uchun @support_bot ga murojaat qiling.",
        reply_markup=back_main_menu_keyboard()
    )


@router.message(F.text == "💬 Telegram chat")
async def telegram_chat_handler(message: Message):
    """Telegram chat"""
    await message.answer(
        "💬 <b>Telegram Chat</b>\n\n"
        "Bizning guruh va kanallar:\n\n"
        "📱 @bot_support_group - Qo'llab-quvvatlash\n"
        "📣 @bot_updates - Yangiliklar",
        reply_markup=back_main_menu_keyboard()
    )


# =================== CALLBACK HANDLERS ===================

@router.callback_query(F.data == "show_referral_link")
async def show_referral_link_callback(callback: CallbackQuery):
    """Referral linkini ko'rsatish"""
    user_id = callback.from_user.id
    user = db.get_user(user_id)
    bot_username = "ForGramBot"  # Bot usernamingizni o'zingiz almashtiring
    
    referral_link = create_referral_link(bot_username, user['referral_code'])
    
    text = f"""
🔗 <b>Mening Referral Linkm</b>

<code>{referral_link}</code>

Har bir taklif qilingan user uchun: {format_money(REFERRAL_BONUS)}

💡 Linkni do'stlaringizga yuboring va pul ishlang!
"""
    
    await callback.message.edit_text(text, reply_markup=referral_menu_keyboard())
    await callback.answer()


@router.callback_query(F.data == "my_referrals")
async def my_referrals_callback(callback: CallbackQuery):
    """Mening referrallarim"""
    user_id = callback.from_user.id
    ref_count = db.get_referral_count(user_id)
    balance = db.get_balance(user_id)
    
    text = f"""
👥 <b>Mening Referrallarim</b>

👨‍👩‍👧‍👦 Jami referrallar: {ref_count}
💰 Referrallar orqali ishlangan: {format_money(ref_count * REFERRAL_BONUS)}
💵 Hozirgi balans: {format_money(balance)}
"""
    
    await callback.message.edit_text(text, reply_markup=referral_menu_keyboard())
    await callback.answer()


@router.callback_query(F.data == "start_withdraw")
async def start_withdraw_callback(callback: CallbackQuery, state: FSMContext):
    """Pul yechish boshlash - state o'rnatish"""
    user_id = callback.from_user.id
    balance = db.get_balance(user_id)
    
    if balance < MIN_WITHDRAW:
        await callback.answer(
            f"❌ Minimal miqdor: {format_money(MIN_WITHDRAW)}", 
            show_alert=True
        )
        return
    
    await state.set_state(UserStates.waiting_for_withdraw_amount)
    await callback.message.edit_text(
        f"""
💳 <b>Pul Yechish</b>

💰 Balans: {format_money(balance)}
📊 Minimal miqdor: {format_money(MIN_WITHDRAW)}

Yechish miqdorini kiriting (raqam):
"""
    )
    
    await callback.answer()


@router.callback_query(F.data == "cancel_withdraw")
async def cancel_withdraw_callback(callback: CallbackQuery, state: FSMContext):
    """Pul yechishni bekor qilish"""
    await state.clear()
    await callback.message.edit_text(
        "❌ Yechish bekor qilindi",
        reply_markup=withdraw_menu_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "enter_promo_code")
async def enter_promo_code_callback(callback: CallbackQuery, state: FSMContext):
    """Promokod kiritish - state o'rnatish"""
    await state.set_state(UserStates.waiting_for_promo_code)
    await callback.message.edit_text(
        "🎁 <b>Promokod Kiriting</b>\n\n"
        "Iltimos, promokodni kiriting:"
    )
    await callback.answer()


@router.callback_query(F.data == "back_main_menu")
async def back_main_menu_callback(callback: CallbackQuery):
    """Asosiy menyuga qaytish"""
    user_id = callback.from_user.id
    user = db.get_user(user_id)
    # balance = format_money(user['balance'])
    
    menu_text = f"""
👤 <b>Bosh sahifa</b>

Quyidagi bo'limdan birini tanlang:
"""
    if user_id in ADMIN_IDS or db.is_admin(user_id):
        await callback.message.edit_text(
            "Bosh sahifa (Admin)",
            reply_markup=admin_menu_keyboard()
        )
    else:
        await callback.message.edit_text(menu_text, reply_markup=main_menu_keyboard())
    await callback.answer()

# =================== STATE HANDLERS (FOYDALANUVCHI) ===================

@router.message(UserStates.waiting_for_promo_code)
async def handle_promo_code(message: Message, state: FSMContext):
    """Promokod inputni qayta ishlash"""
    user_id = message.from_user.id
    promo_code = message.text.strip()
    
    success, result_text = db.use_promo_code(user_id, promo_code)
    
    await message.answer(result_text, reply_markup=promo_code_keyboard())
    await state.clear()


@router.message(UserStates.waiting_for_withdraw_amount)
async def handle_withdraw_amount(message: Message, state: FSMContext):
    """Pul yechish miqdorini qayta ishlash"""
    user_id = message.from_user.id
    text = message.text.strip()
    
    if not text.isdigit():
        await message.answer(
            "❌ Iltimos, faqat raqam kiriting!",
            reply_markup=withdraw_menu_keyboard()
        )
        return
    
    amount = int(text)
    balance = db.get_balance(user_id)
    
    if amount < MIN_WITHDRAW:
        await message.answer(
            f"❌ Minimal miqdor: {format_money(MIN_WITHDRAW)}",
            reply_markup=withdraw_menu_keyboard()
        )
        return
    
    if amount > balance:
        await message.answer(
            f"❌ Yetarli balans yo'q!\n"
            f"Mavjud: {format_money(balance)}",
            reply_markup=withdraw_menu_keyboard()
        )
        return
    
    # Miqdorni state'da saqlash
    await state.update_data(withdraw_amount=amount)
    
    # Tasdiqlanishni so'rash
    text = f"""
💳 <b>Pul Yechishni Tasdiqlang</b>

💰 Miqdor: {format_money(amount)}
💵 Balans: {format_money(balance - amount)}

Tasdiqlaysizmi?
"""
    
    await message.answer(
        text, 
        reply_markup=confirm_withdraw_keyboard(amount)
    )
    await state.clear()


# =================== STATE HANDLERS (ADMIN) ===================

@router.message(AdminStates.waiting_for_admin_id)
async def handle_admin_id(message: Message, state: FSMContext):
    """Admin ID'sini qayta ishlash"""
    text = message.text.strip()
    
    if not text.isdigit():
        await message.answer(
            "❌ Iltimos, faqat raqam kiriting!",
            reply_markup=admin_management_keyboard()
        )
        await state.clear()
        return
    
    new_admin_id = int(text)
    
    if db.add_admin(new_admin_id):
        await message.answer(f"✅ Yangi Admin qo'shildi: {new_admin_id}", reply_markup=admin_management_keyboard())
    else:
        await message.answer("❌ Admin allaqachon mavjud!", reply_markup=admin_management_keyboard())
    
    await state.clear()


@router.message(AdminStates.waiting_for_user_balance)
async def handle_user_balance_id(message: Message, state: FSMContext):
    """Balansga qo'shish uchun User ID'sini qayta ishlash"""
    text = message.text.strip()
    
    if not text.isdigit():
        await message.answer(
            "❌ Iltimos, User ID'sini kiriting (faqat raqam)!",
            reply_markup=balance_management_keyboard()
        )
        await state.clear()
        return
    
    user_id = int(text)
    await state.update_data(target_user_id=user_id)
    await state.set_state(AdminStates.waiting_for_balance_amount)
    
    await message.answer(
        f"✅ User ID qabul qilindi: {user_id}\n\n"
        "<b>Qadamni 2:</b> Qo'shiladigan miqdorni kiriting"
    )


@router.message(AdminStates.waiting_for_balance_amount)
async def handle_balance_amount(message: Message, state: FSMContext):
    """Balansga qo'shish miqdorini qayta ishlash"""
    text = message.text.strip()
    
    if not text.isdigit():
        await message.answer(
            "❌ Iltimos, miqdorni kiriting (faqat raqam)!",
            reply_markup=balance_management_keyboard()
        )
        await state.clear()
        return
    
    amount = int(text)
    data = await state.get_data()
    target_user_id = data.get('target_user_id')
    
    if db.add_balance(target_user_id, amount, "Admin tomonidan qo'shildi"):
        await message.answer(
            f"✅ {format_money(amount)} {target_user_id} ga qo'shildi!",
            reply_markup=balance_management_keyboard()
        )
        await message.bot.send_message(target_user_id, f"💰 Sizning balansingizga {format_money(amount)} qo'shildi! (Admin tomonidan)")
    else:
        await message.answer("❌ Xatolik yuz berdi!", reply_markup=balance_management_keyboard())
    
    await state.clear()


@router.message(AdminStates.waiting_for_channel_id)
async def handle_channel_id(message: Message, state: FSMContext):
    """Kanal ID'sini qayta ishlash"""
    text = message.text.strip()
    
    if not text.lstrip('-').isdigit():
        await message.answer(
            "❌ Iltimos, to'g'ri kanal ID'sini kiriting! (-1001234567890 kabi)",
            reply_markup=channel_management_keyboard()
        )
        await state.clear()
        return
    
    channel_id = int(text)
    await state.update_data(channel_id=channel_id)
    await state.set_state(AdminStates.waiting_for_channel_name)
    
    await message.answer(
        f"✅ Kanal ID qabul qilindi: {channel_id}\n\n"
        "<b>Qadamni 2:</b> Kanal nomini kiriting (@mychannel kabi)"
    )


@router.message(AdminStates.waiting_for_channel_name)
async def handle_channel_name(message: Message, state: FSMContext):
    """Kanal nomini qayta ishlash"""
    channel_name = message.text.strip()
    data = await state.get_data()
    channel_id = data.get('channel_id')
    
    if not channel_name:
        await message.answer(
            "❌ Kanal nomi bo'sh bo'lishi mumkin emas!",
            reply_markup=channel_management_keyboard()
        )
        await state.clear()
        return
    
    if db.add_channel(channel_id, channel_name):
        await message.answer(
            f"✅ Kanal qo'shildi: {channel_name}",
            reply_markup=channel_management_keyboard()
        )
    else:
        await message.answer(
            "❌ Kanal allaqachon mavjud!",
            reply_markup=channel_management_keyboard()
        )
    
    await state.clear()


@router.message(AdminStates.waiting_for_broadcast)
async def handle_broadcast(message: Message, state: FSMContext):
    """Broadcast xabarni qayta ishlash - barcha user'larga yuborish"""
    user_id = message.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await message.answer("❌ Sizda huquq yo'q!")
        await state.clear()
        return
    
    broadcast_text = message.text.strip()
    
    if not broadcast_text:
        await message.answer(
            "❌ Broadcast matni bo'sh bo'lishi mumkin emas!",
            reply_markup=admin_menu_keyboard()
        )
        await state.clear()
        return
    
    users = db.get_all_users()
    count = 0
    failed = 0
    
    await message.answer("⏳ Broadcast yuborilmoqda...", reply_markup=admin_menu_keyboard())
    
    for user in users:
        try:
            await message.bot.send_message(
                user['user_id'], 
                f"📢 <b>Xabari Adminddan</b>\n\n{broadcast_text}"
            )
            count += 1
        except Exception as e:
            failed += 1
            print(f"❌ Xatolik {user['user_id']} ga yuborishda: {str(e)}")
    
    result_text = f"""
✅ <b>Broadcast Yakunlandi</b>

📨 Yuborildi: {count} ta
❌ Xatolik: {failed} ta
👥 Jami: {len(users)} ta
"""
    
    await message.answer(result_text, reply_markup=admin_menu_keyboard())
    await state.clear()


@router.message(AdminStates.waiting_for_search_user)
async def handle_search_user(message: Message, state: FSMContext):
    """User qidirish - ID bilan"""
    user_id_to_search = message.text.strip()
    
    if not user_id_to_search.isdigit():
        await message.answer(
            "❌ Iltimos, User ID'sini kiriting (faqat raqam)!",
            reply_markup=user_management_keyboard()
        )
        await state.clear()
        return
    
    search_id = int(user_id_to_search)
    user = db.get_user(search_id)
    
    if not user:
        await message.answer(
            f"❌ User topilmadi: {search_id}",
            reply_markup=user_management_keyboard()
        )
        await state.clear()
        return
    
    ref_count = db.get_referral_count(search_id)
    
    user_info = f"""
👤 <b>User Ma'lumotlari</b>

🆔 User ID: <code>{search_id}</code>
📱 Username: @{user['username']}
💰 Balans: {format_money(user['balance'])}
👥 Referrallar: {ref_count}
📅 A'zolik: {format_date(user['created_at'])}
🔗 Referral kodi: {user['referral_code']}
"""
    
    await message.answer(user_info, reply_markup=user_management_keyboard())
    await state.clear()


@router.message(AdminStates.waiting_for_block_user)
async def handle_block_user(message: Message, state: FSMContext):
    """User bloklash"""
    user_id_to_block = message.text.strip()
    
    if not user_id_to_block.isdigit():
        await message.answer(
            "❌ Iltimos, User ID'sini kiriting (faqat raqam)!",
            reply_markup=balance_management_keyboard()
        )
        await state.clear()
        return
    
    block_id = int(user_id_to_block)
    user = db.get_user(block_id)
    
    if not user:
        await message.answer(
            f"❌ User topilmadi: {block_id}",
            reply_markup=balance_management_keyboard()
        )
        await state.clear()
        return
    
    # Check if user is already blocked
    if user.get('is_blocked', 0) == 1:
        await message.answer(
            f"⚠️ User allaqachon bloklangan: {block_id}",
            reply_markup=balance_management_keyboard()
        )
        await state.clear()
        return
    
    # Block user
    if db.block_user(block_id):
        await message.answer(
            f"🚫 User bloklandi: {block_id}",
            reply_markup=balance_management_keyboard()
        )
        try:
            await message.bot.send_message(block_id, "🚫 Sizning akkauntingiz admin tomonidan bloklandi!")
        except:
            pass
    else:
        await message.answer(
            "❌ Xatolik yuz berdi!",
            reply_markup=balance_management_keyboard()
        )
    
    await state.clear()


@router.message(AdminStates.waiting_for_unblock_user)
async def handle_unblock_user(message: Message, state: FSMContext):
    """User blockdan chiqarish"""
    user_id_to_unblock = message.text.strip()
    
    if not user_id_to_unblock.isdigit():
        await message.answer(
            "❌ Iltimos, User ID'sini kiriting (faqat raqam)!",
            reply_markup=balance_management_keyboard()
        )
        await state.clear()
        return
    
    unblock_id = int(user_id_to_unblock)
    user = db.get_user(unblock_id)
    
    if not user:
        await message.answer(
            f"❌ User topilmadi: {unblock_id}",
            reply_markup=balance_management_keyboard()
        )
        await state.clear()
        return
    
    # Check if user is already active
    if user.get('is_blocked', 0) == 0:
        await message.answer(
            f"⚠️ User allaqachon faol: {unblock_id}",
            reply_markup=balance_management_keyboard()
        )
        await state.clear()
        return
    
    # Unblock user
    if db.unblock_user(unblock_id):
        await message.answer(
            f"✅ User blockdan chiqarildi: {unblock_id}",
            reply_markup=balance_management_keyboard()
        )
        try:
            await message.bot.send_message(unblock_id, "✅ Sizning akkauntingiz admin tomonidan yoniq qilindi!")
        except:
            pass
    else:
        await message.answer(
            "❌ Xatolik yuz berdi!",
            reply_markup=balance_management_keyboard()
        )
    
    await state.clear()


@router.message(AdminStates.waiting_for_withdraw_user)
async def handle_withdraw_user(message: Message, state: FSMContext):
    """Balansdan pul ayirish uchun User ID'sini qayta ishlash"""
    text = message.text.strip()
    
    if not text.isdigit():
        await message.answer(
            "❌ Iltimos, User ID'sini kiriting (faqat raqam)!",
            reply_markup=balance_management_keyboard()
        )
        await state.clear()
        return
    
    user_id = int(text)
    user = db.get_user(user_id)
    
    if not user:
        await message.answer(
            f"❌ User topilmadi: {user_id}",
            reply_markup=balance_management_keyboard()
        )
        await state.clear()
        return
    
    await state.update_data(target_user_id=user_id)
    await state.set_state(AdminStates.waiting_for_withdraw_user_amount)
    
    await message.answer(
        f"✅ User ID qabul qilindi: {user_id}\n"
        f"💰 Balans: {format_money(user['balance'])}\n\n"
        "<b>Qadamni 2:</b> Ayirish miqdorini kiriting"
    )


@router.message(AdminStates.waiting_for_withdraw_user_amount)
async def handle_withdraw_user_amount(message: Message, state: FSMContext):
    """Balansdan pul ayirish - miqdor"""
    text = message.text.strip()
    
    if not text.isdigit():
        await message.answer(
            "❌ Iltimos, miqdorni kiriting (faqat raqam)!",
            reply_markup=balance_management_keyboard()
        )
        await state.clear()
        return
    
    amount = int(text)
    data = await state.get_data()
    target_user_id = data.get('target_user_id')
    user = db.get_user(target_user_id)
    
    if not user:
        await message.answer("❌ User topilmadi!", reply_markup=balance_management_keyboard())
        await state.clear()
        return
    
    if amount > user['balance']:
        await message.answer(
            f"❌ User balansda yetarli pul yo'q!\n"
            f"Mavjud: {format_money(user['balance'])}",
            reply_markup=balance_management_keyboard()
        )
        await state.clear()
        return
    
    # Withdraw balance (subtract)
    if db.withdraw_balance(target_user_id, amount):
        await message.answer(
            f"✅ {format_money(amount)} {target_user_id} dan ayirildi!",
            reply_markup=balance_management_keyboard()
        )
        try:
            await message.bot.send_message(
                target_user_id, 
                f"⚠️ Sizning balansingizdan {format_money(amount)} admin tomonidan ayirildi!\n"
                f"Qolgan balans: {format_money(user['balance'] - amount)}"
            )
        except:
            pass
    else:
        await message.answer("❌ Xatolik yuz berdi!", reply_markup=balance_management_keyboard())
    
    await state.clear()


# =================== CANCEL HANDLERS ===================

# (Barcha cancel handler'lari yuqorida mavjud)


# =================== OLD GENERIC HANDLERS O'CHIRILDI ===================
# Ular FSM bilan almashtirildi


