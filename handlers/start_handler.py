"""
/start kommandasi handleri
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from database import db
from config import ADMIN_IDS
from utils.helper import generate_referral_code, create_referral_link, format_money, rate_limiter
from keyboards.user_keyboards import contact_keyboard, subscribe_check_keyboard, main_menu_keyboard, admin_menu_keyboard, channels_keyboard
import re

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message):
    """Start kommandasi handler"""
    
    # Rate limiting (spamdan himoya)
    if not rate_limiter.check_rate_limit(message.from_user.id, "start", limit=5):
        await message.answer("⏱️ Juda tez so'rov. Biroz vaqt oldingni!")
        return
    
    user_id = message.from_user.id
    username = message.from_user.username or f"user_{user_id}"
    
    # Foydalanuvchi allaqachon mavjudmi?
    if db.user_exists(user_id):
        # Admin tekshirish
        if user_id in ADMIN_IDS or db.is_admin(user_id):
            await message.answer(
                "👑 <b>Admin Panelga xush kelibsiz!</b>\n\n"
                "Boshqarish uchun tugmalarni tanlang:",
                reply_markup=admin_menu_keyboard()
            )
        else:
            # Obuna statusini tekshirish
            await check_subscription_required(message, user_id)
        return
    
    # Referral code tekshirish
    referred_by = None
    args = message.text.split()
    
    if len(args) > 1:
        ref_code = args[1]
        referred_by_id = db.get_user_by_referral_code(ref_code)
        
        if referred_by_id and referred_by_id != user_id:
            referred_by = referred_by_id
    
    # Yangi referral code yaratish
    referral_code = generate_referral_code()
    while db.get_user_by_referral_code(referral_code):
        referral_code = generate_referral_code()
    
    # Userni bazaga qo'shish
    if db.add_user(user_id, username, referral_code, referred_by):
        welcome_text = f"""
👋 <b>Xush kelibsiz, {username}!</b>

📱 Iltimos, telefon raqamingizni ulashing:
"""
        await message.answer(welcome_text, reply_markup=contact_keyboard())
    else:
        await message.answer("❌ Xatolik yuz berdi. Qayta urinib ko'ring.")


@router.message(F.contact)
async def contact_received(message: Message):
    """Telefon raqam qabul qilish va obuna tekshirish"""
    
    user_id = message.from_user.id
    phone = message.contact.phone_number
    
    # Telefon raqamini saqlash
    if db.update_user_phone(user_id, phone):
        await message.answer(
            "✅ Telefon raqamingiz saqlandi!\n\n"
            "📲 Majburiy kanallarga obuna bo'lishingiz kerak..."
        )
        
        # Obuna tekshirish
        await check_subscription_and_process_referral(message, user_id)
    else:
        await message.answer("❌ Xatolik yuz berdi.")


async def check_subscription_and_process_referral(message: Message, user_id: int):
    """Obunani tekshirish va agar obunali bo'lsa referral bonusni berish"""
    channels = db.get_all_channels()
    
    if not channels:
        # Agar kanal bo'lmasa, referral bonusni o'z vaqtida berish
        await process_referral_bonus(message, user_id)
        await show_main_menu(message, user_id)
        return
    
    not_subscribed = []
    
    for channel in channels:
        try:
            member = await message.bot.get_chat_member(
                channel['channel_id'], 
                user_id
            )
            
            if member.status not in ['member', 'administrator', 'creator']:
                not_subscribed.append(channel)
        except Exception as e:
            print(f"Obuna tekshirish xatoligi: {e}")
            not_subscribed.append(channel)
    
    if not_subscribed:
        # Obuna bo'lmagan kanallar - so'rash
        await message.answer(
            f"""
🔔 <b>Majburiy Obuna</b>

Iltimos, quyidagi kanallarga obuna bo'ling:
""",
            reply_markup=channels_keyboard(not_subscribed)
        )
    else:
        # Hammaga obuna bo'ldi - referral bonusni berish
        await process_referral_bonus(message, user_id)
        await show_main_menu(message, user_id)


async def check_subscription_required(message: Message, user_id: int):
    """Obuna tekshirish va keraksa so'rash"""
    channels = db.get_all_channels()
    
    if not channels:
        # Agar kanal bo'lmasa, to'g'ridan-to'g'ri asosiy menyuga o'tish
        await show_main_menu(message, user_id)
        return
    
    not_subscribed = []
    
    for channel in channels:
        try:
            member = await message.bot.get_chat_member(
                channel['channel_id'], 
                user_id
            )
            
            if member.status not in ['member', 'administrator', 'creator']:
                not_subscribed.append(channel)
        except Exception as e:
            print(f"Obuna tekshirish xatoligi: {e}")
            not_subscribed.append(channel)
    
    if not_subscribed:
        # Obuna bo'lmagan kanallar - so'rash
        await message.answer(
            f"""
🔔 <b>Majburiy Obuna</b>

Iltimos, quyidagi kanallarga obuna bo'ling:
""",
            reply_markup=channels_keyboard(not_subscribed)
        )
    else:
        # Hammaga obuna bo'ldi - asosiy menyuni ko'rsatish
        if user_id in ADMIN_IDS or db.is_admin(user_id):
            await message.answer(
                "👑 <b>Admin Panelga xush kelibsiz!</b>\n\n"
                "Boshqarish uchun tugmalarni tanlang:",
                reply_markup=admin_menu_keyboard()
            )
        else:
            await show_main_menu(message, user_id)


async def process_referral_bonus(message: Message, user_id: int):
    """Referral bonusni berish (faqat obunali bo'lgandan keyin)"""
    from config import REFERRAL_BONUS
    
    user = db.get_user(user_id)
    
    # Agar referral bilan kirilgan bo'lsa
    if user and user.get('referred_by'):
        referrer_id = user['referred_by']
        
        # Referrer'ga bonus berish
        if db.add_balance(referrer_id, REFERRAL_BONUS, f"Yangi referral: {user_id}"):
            try:
                await message.bot.send_message(
                    referrer_id,
                    f"🎉 <b>Yangi Referral!</b>\n\n"
                    f"Sizning do'stingiz ro'yhatdan o'tdi!\n"
                    f"💰 Bonus: {format_money(REFERRAL_BONUS)}"
                )
            except:
                pass
        
        # Referral recordini yozish
        db.add_referral(referrer_id, user_id, REFERRAL_BONUS)


async def show_main_menu(message: Message, user_id: int):
    """Asosiy menyuni ko'rsatish"""
    user = db.get_user(user_id)
    balance = format_money(user['balance'])
    Admin_text = f"""👑 <b>Admin Panelga xush kelibsiz!</b>"""
    menu_text = f"""
👤 <b>Bosh sahifa</b>

💰 Balans: {balance}
👥 Referrallar: {db.get_referral_count(user_id)}

Quyidagi bo'limdan birini tanlang:
"""
    if user_id in ADMIN_IDS or db.is_admin(user_id):
        await message.answer(
            Admin_text,
            reply_markup=admin_menu_keyboard()
        )
    else:
        await message.answer(menu_text, reply_markup=main_menu_keyboard())
