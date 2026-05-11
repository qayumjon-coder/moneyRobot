"""
Callback handlerlari (tugmalar va qo'ng'iroqlar)
"""
from aiogram import Router, F
from aiogram.types import CallbackQuery
from database import db
from config import ADMIN_IDS, MIN_WITHDRAW, REFERRAL_BONUS
from utils.helper import format_money, rate_limiter
from keyboards.user_keyboards import withdraw_menu_keyboard, confirm_withdraw_keyboard, subscribe_check_keyboard

router = Router()


# =================== WITHDRAWAL CONFIRMATION ===================

@router.callback_query(F.data.startswith("confirm_withdraw_"))
async def confirm_withdraw_callback(callback: CallbackQuery):
    """Pul yechishni tasdiqlash"""
    user_id = callback.from_user.id
    
    try:
        amount = int(callback.data.replace("confirm_withdraw_", ""))
    except ValueError:
        await callback.answer("❌ Xatolik!", show_alert=True)
        return
    
    balance = db.get_balance(user_id)
    
    if amount < MIN_WITHDRAW or amount > balance:
        await callback.answer("❌ Noto'g'ri miqdor!", show_alert=True)
        return
    
    # Rate limiting
    if not rate_limiter.check_rate_limit(user_id, "withdraw", limit=3, time_window=3600):
        await callback.answer("⏱️ Soat ichida maksimal 3 ta so'rov!", show_alert=True)
        return
    
    # Balansdan ayirish
    if db.withdraw_balance(user_id, amount):
        await callback.message.edit_text(
            f"""
✅ <b>Pul Yechish So'rovi Yuborildi</b>

💰 Miqdor: {format_money(amount)}
⏳ Holati: Kutilmoqda

Admin tomonidan tekshiriladi. Biroz vaqt kuting...
"""
        )
        
        # Adminga bildirishnoma yuborish
        admins = [user_id for user_id in ADMIN_IDS if user_id]
        admins.extend(db.get_all_admins())
        admins = list(set(admins))
        
        for admin_id in admins:
            try:
                await callback.bot.send_message(
                    admin_id,
                    f"""
🔔 <b>Yangi Pul Yechish So'rovi</b>

👤 User ID: {user_id}
💰 Miqdor: {format_money(amount)}
⏳ Holati: Kutilmoqda
                    """
                )
            except Exception as e:
                print(f"Admin bildirishnomasi yuborilmadi: {e}")
    else:
        await callback.answer("❌ Balans yetarli emas!", show_alert=True)


# =================== SUBSCRIPTION CHECK ===================

@router.callback_query(F.data == "check_subscription")
async def check_subscription_callback(callback: CallbackQuery):
    """Obuna tekshirish"""
    user_id = callback.from_user.id
    
    channels = db.get_all_channels()
    
    if not channels:
        # Agar kanal bo'lmasa, to'g'ridan-to'g'ri asosiy menyuga o'tish
        from handlers.start_handler import show_main_menu
        await show_main_menu(callback.message, user_id)
        await callback.answer()
        return
    
    not_subscribed = []
    
    for channel in channels:
        try:
            member = await callback.bot.get_chat_member(
                channel['channel_id'], 
                user_id
            )
            
            if member.status not in ['member', 'administrator', 'creator']:
                not_subscribed.append(channel)
        except Exception as e:
            print(f"Obuna tekshirish xatoligi: {e}")
            not_subscribed.append(channel)
    
    if not_subscribed:
        # Obuna bo'lmagan kanallar
        from keyboards.user_keyboards import channels_keyboard
        
        try:
            await callback.message.edit_text(
                f"""
🔔 <b>Majburiy Obuna</b>

Iltimos, quyidagi kanallarga obuna bo'ling:
""",
                reply_markup=channels_keyboard(not_subscribed)
            )
        except Exception as e:
            # Agar xabar o'zgarmasa, alert ko'rsatamiz
            await callback.answer(
                f"⚠️ Iltimos, {len(not_subscribed)} ta kanallarga obuna bo'ling kerak!", 
                show_alert=True
            )
        else:
            await callback.answer()
    else:
        # Hammaga obuna bo'ldi - referral bonusni berish
        await callback.answer("✅ Barcha kanallarga obuna bo'lgansiz!", show_alert=True)
        
        from handlers.start_handler import show_main_menu, process_referral_bonus
        await process_referral_bonus(callback.message, user_id)
        await show_main_menu(callback.message, user_id)



# =================== PROMO CODE HANDLERS ===================

@router.callback_query(F.data == "enter_promo_code")
async def enter_promo_code_callback(callback: CallbackQuery):
    """Promokod kiritish"""
    await callback.message.edit_text(
        "🎁 <b>Promokod Kiriting</b>\n\n"
        "Promokodni kiriting (MASALAN: WELCOME2024):"
    )
    await callback.answer()


# =================== WITHDRAWAL HISTORY ===================

@router.callback_query(F.data == "withdraw_history")
async def withdraw_history_callback(callback: CallbackQuery):
    """Pul yechish tarixi"""
    user_id = callback.from_user.id
    
    history_text = "📜 <b>Pul Yechish Tarixi</b>\n\n"
    
    # Bu joyda transaksiyalarni chiqarish mumkin
    # Hozirda oddiy xabar
    history_text += "Tarixi yo'q yoki tuzilmoqda."
    
    await callback.message.edit_text(history_text, reply_markup=withdraw_menu_keyboard())
    await callback.answer()


# =================== SEARCH USER (ADMIN) ===================

@router.callback_query(F.data == "search_user")
async def search_user_callback(callback: CallbackQuery):
    """User qidirish (Admin)"""
    user_id = callback.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await callback.answer("❌ Sizda huquq yo'q!", show_alert=True)
        return
    
    await callback.message.edit_text(
        "🔍 <b>User Qidirish</b>\n\n"
        "User ID'sini kiriting:"
    )
    await callback.answer()


# =================== BLOCK USER (ADMIN) ===================

@router.callback_query(F.data == "block_user_admin")
async def block_user_admin_callback(callback: CallbackQuery):
    """Userni bloklash (Admin)"""
    user_id = callback.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await callback.answer("❌ Sizda huquq yo'q!", show_alert=True)
        return
    
    await callback.message.edit_text(
        "🚫 <b>Userni Bloklash</b>\n\n"
        "User ID'sini kiriting:"
    )
    await callback.answer()


# =================== UNBLOCK USER (ADMIN) ===================

@router.callback_query(F.data == "unblock_user_admin")
async def unblock_user_admin_callback(callback: CallbackQuery):
    """Userni blokdan chiqarish (Admin)"""
    user_id = callback.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await callback.answer("❌ Sizda huquq yo'q!", show_alert=True)
        return
    
    await callback.message.edit_text(
        "✅ <b>Userni Blokdan Chiqarish</b>\n\n"
        "User ID'sini kiriting:"
    )
    await callback.answer()


# =================== REMOVE CHANNEL (ADMIN) ===================

@router.callback_query(F.data == "remove_channel")
async def remove_channel_callback(callback: CallbackQuery):
    """Kanalni o'chirish (Admin)"""
    user_id = callback.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await callback.answer("❌ Sizda huquq yo'q!", show_alert=True)
        return
    
    await callback.message.edit_text(
        "➖ <b>Kanalni O'chirish</b>\n\n"
        "Kanal ID'sini kiriting:"
    )
    await callback.answer()


# =================== ADMIN REMOVE BALANCE ===================

@router.callback_query(F.data == "admin_remove_balance")
async def admin_remove_balance_callback(callback: CallbackQuery):
    """Admin - balansdan ayirish"""
    user_id = callback.from_user.id
    
    if not (user_id in ADMIN_IDS or db.is_admin(user_id)):
        await callback.answer("❌ Sizda huquq yo'q!", show_alert=True)
        return
    

    await callback.message.edit_text(
        "➖ <b>Balansdan Pul Ayirish</b>\n\n"
        "Formati: <code>USER_ID MIQDOR</code>\n"
        "Misol: <code>123456789 5000</code>"
    )
    await callback.answer()
