"""
Foydalanuvchi va Admin tugmaları (Keyboards)
"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton


# =================== USER KEYBOARDS ===================

def main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Asosiy menyu tugmalari"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="💰 Pul ishlash")],
            [KeyboardButton(text="👤 Profil"), KeyboardButton(text="💳 Pul yechish")],
            [KeyboardButton(text="📢 To'lovlar kanali"), KeyboardButton(text="ℹ️ Biz haqimizda")],
            [KeyboardButton(text="💬 Telegram chat")],
        ],
        resize_keyboard=True
    )


def contact_keyboard() -> ReplyKeyboardMarkup:
    """Telefon raqam yuborish tugmasi"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📱 Telefon raqamni yuborish", request_contact=True)],
            # [KeyboardButton(text="⬅️ Ortga")],
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )


def subscribe_check_keyboard() -> InlineKeyboardMarkup:
    """Obuna tekshirish tugmasi"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Tekshirish", callback_data="check_subscription")],
        ]
    )


def channels_keyboard(channels: list) -> InlineKeyboardMarkup:
    """Kanallar tugmalari keyboard'i"""
    buttons = []
    for channel in channels:
        channel_name = channel.get('channel_name', '').lstrip('@')
        buttons.append([
            InlineKeyboardButton(
                text=f"📢 {channel.get('channel_name')}",
                url=f"https://t.me/{channel_name}"
            )
        ])
    
    # Tekshirish tugmasi qo'shish
    buttons.append([InlineKeyboardButton(text="✅ Tekshirish", callback_data="check_subscription")])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def referral_menu_keyboard() -> InlineKeyboardMarkup:
    """Referral menyu"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📋 Referral linkini ko'rish", callback_data="show_referral_link")],
            [InlineKeyboardButton(text="💰 Referrallar", callback_data="my_referrals")],
            # [InlineKeyboardButton(text="⬅️ Ortga", callback_data="back_main_menu")],
        ]
    )


def withdraw_menu_keyboard() -> InlineKeyboardMarkup:
    """Pul yechish menyu"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💸 Pul yechish", callback_data="start_withdraw")],
            [InlineKeyboardButton(text="📜 Tarix", callback_data="withdraw_history")],
            # [InlineKeyboardButton(text="⬅️ Ortga", callback_data="back_main_menu")],
        ]
    )


def promo_code_keyboard() -> InlineKeyboardMarkup:
    """Promokod kiritish"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🎁 Promokodni kiritish", callback_data="enter_promo_code")],
            # [InlineKeyboardButton(text="⬅️ Ortga", callback_data="back_main_menu")],
        ]
    )


def confirm_withdraw_keyboard(amount: int) -> InlineKeyboardMarkup:
    """Pul yechish tasdiqlanishi"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"confirm_withdraw_{amount}")],
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel_withdraw")],
        ]
    )


def back_main_menu_keyboard() -> InlineKeyboardMarkup:
    """Asosiy menyuga orga tugmasi"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            # [InlineKeyboardButton(text="⬅️ Asosiy menyu", callback_data="back_main_menu")],
        ]
    )


# =================== ADMIN KEYBOARDS ===================

def admin_menu_keyboard() -> ReplyKeyboardMarkup:
    """Asosiy menyu tugmalari Admin uchun"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="💰 Pul ishlash")],
            [KeyboardButton(text="👤 Profil"), KeyboardButton(text="💳 Pul yechish")],
            [KeyboardButton(text="📢 To'lovlar kanali"), KeyboardButton(text="🛂Boshqarish")],
            [KeyboardButton(text="💬 Telegram chat")],
        ],
        resize_keyboard=True
    )

def admin_control_keyboard() -> ReplyKeyboardMarkup:
    """Admin menyu"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📊 Statistika")],
            [KeyboardButton(text="👥 Foydalanuvchilar"), KeyboardButton(text="💰 Balans")],
            [KeyboardButton(text="📢 Broadcast"), KeyboardButton(text="🛠 Kanallar")],
            [KeyboardButton(text="👑 Admin boshqaruvi")],
            # [KeyboardButton(text="🚪 Chiqish")],
        ],
        resize_keyboard=True
    )

def user_management_keyboard() -> InlineKeyboardMarkup:
    """Foydalanuvchi boshqaruvi"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📋 Ro'yxatni ko'rish", callback_data="list_users")],
            [InlineKeyboardButton(text="🔍 User qidirish", callback_data="search_user")],
            [InlineKeyboardButton(text="🚫 Bloklash", callback_data="block_user_admin")],
            [InlineKeyboardButton(text="✅ Blokdan chiqarish", callback_data="unblock_user_admin")],
            # [InlineKeyboardButton(text="⬅️ Ortga", callback_data="admin_back")],
        ]
    )


def balance_management_keyboard() -> InlineKeyboardMarkup:
    """Balans boshqaruvi"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="➕ Pul qo'shish", callback_data="admin_add_balance")],
            [InlineKeyboardButton(text="➖ Pul ayirish", callback_data="admin_remove_balance")],
            # [InlineKeyboardButton(text="⬅️ Ortga", callback_data="admin_back")],
        ]
    )


def channel_management_keyboard() -> InlineKeyboardMarkup:
    """Kanal boshqaruvi"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="➕ Kanal qo'shish", callback_data="add_channel")],
            [InlineKeyboardButton(text="➖ Kanal o'chirish", callback_data="remove_channel")],
            [InlineKeyboardButton(text="📋 Kanallar ro'yxati", callback_data="list_channels")],
            # [InlineKeyboardButton(text="⬅️ Ortga", callback_data="admin_back")],
        ]
    )


def admin_management_keyboard() -> InlineKeyboardMarkup:
    """Admin boshqaruvi"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="➕ Admin qo'shish", callback_data="add_admin")],
            [InlineKeyboardButton(text="📋 Admin ro'yxati", callback_data="list_admins")],
            # [InlineKeyboardButton(text="⬅️ Ortga", callback_data="admin_back")],
        ]
    )


def withdrawal_requests_keyboard() -> InlineKeyboardMarkup:
    """Pul yechish so'rovlari"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Tasdiqlash", callback_data="approve_withdrawal")],
            [InlineKeyboardButton(text="❌ Rad etish", callback_data="reject_withdrawal")],
        ]
    )
