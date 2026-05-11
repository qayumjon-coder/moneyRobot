"""
Admin panel handlerlari
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from database import db
from config import ADMIN_IDS
from keyboards.user_keyboards import (
    admin_menu_keyboard, user_management_keyboard,
    balance_management_keyboard, channel_management_keyboard,
    admin_management_keyboard, back_main_menu_keyboard, admin_control_keyboard
)
from utils.helper import format_money, format_date

router = Router()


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
async def broadcast_handler(message: Message):
    """Broadcast (barcha userlarga xabar)"""
    user_id = message.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await message.answer("❌ Sizda huquq yo'q!")
        return
    
    await message.answer(
        "📢 <b>Broadcast</b>\n\n"
        "Barcha userlarga yuborilacak xabarni kiriting:"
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
        reply_markup=None
    )


# =================== CALLBACK HANDLERS ===================

@router.callback_query(F.data == "list_users")
async def list_users_callback(callback: CallbackQuery):
    """Foydalanuvchilar ro'yxatini ko'rsatish"""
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
    
    await callback.message.edit_text(users_text, reply_markup=user_management_keyboard())
    await callback.answer()


@router.callback_query(F.data == "add_admin")
async def add_admin_callback(callback: CallbackQuery):
    """Admin qo'shish"""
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
async def admin_add_balance_callback(callback: CallbackQuery):
    """Admin - balansga qo'shish"""
    await callback.message.edit_text(
        "💰 <b>Balansga Pul Qo'shish</b>\n\n"
        "Formati: <code>USER_ID MIQDOR</code>\n"
        "Misol: <code>123456789 10000</code>"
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
async def add_channel_callback(callback: CallbackQuery):
    """Kanal qo'shish"""
    await callback.message.edit_text(
        "➕ <b>Kanal Qo'shish</b>\n\n"
        "Formati: <code>CHANNEL_ID CHANNEL_NAME</code>\n"
        "Misol: <code>-1001234567890 @mychannel</code>"
    )
    await callback.answer()


@router.callback_query(F.data == "list_channels")
async def list_channels_callback(callback: CallbackQuery):
    """Kanallar ro'yxati"""
    channels = db.get_all_channels()
    
    if not channels:
        text = "📭 <b>Kanallar yo'q</b>"
    else:
        text = "📋 <b>Majburiy Obuna Kanallar</b>\n\n"
        for ch in channels:
            text += f"🔗 {ch['channel_name']} (ID: {ch['channel_id']})\n"
    
    await callback.message.edit_text(text, reply_markup=channel_management_keyboard())
    await callback.answer()


# =================== TEXT INPUT HANDLERS (ADMIN) ===================

@router.message(F.text)
async def admin_text_input(message: Message):
    """Admin text input"""
    user_id = message.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        return
    
    text = message.text.strip()
    parts = text.split()
    
    # Admin qo'shish
    if len(parts) == 1 and parts[0].isdigit():
        new_admin_id = int(parts[0])
        if db.add_admin(new_admin_id):
            await message.answer(f"✅ Admin qo'shildi: {new_admin_id}")
        else:
            await message.answer("❌ Admin allaqachon mavjud!")
        return
    
    # Balansga qo'shish (USER_ID MIQDOR)
    if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
        target_user_id = int(parts[0])
        amount = int(parts[1])
        
        if db.add_balance(target_user_id, amount, f"Admin tomonidan qo'shildi"):
            await message.answer(
                f"✅ {format_money(amount)} {target_user_id} ga qo'shildi!"
            )
        else:
            await message.answer("❌ Xatolik yuz berdi!")
        return
    
    # Kanal qo'shish (CHANNEL_ID CHANNEL_NAME)\n    if len(parts) == 2 and parts[0].lstrip('-').isdigit():
        try:
            channel_id = int(parts[0])
            channel_name = parts[1]
            
            if db.add_channel(channel_id, channel_name):
                await message.answer(f"✅ Kanal qo'shildi: {channel_name}")
            else:
                await message.answer("❌ Kanal allaqachon mavjud!")
        except Exception as e:
            await message.answer(f"❌ Xatolik: {str(e)}")
        return
