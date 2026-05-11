"""
Telegram bot FSM states (Holat Boshqaruvi)
"""
from aiogram.fsm.state import State, StatesGroup


class UserStates(StatesGroup):
    """Oddiy foydalanuvchi state'lari"""
    waiting_for_promo_code = State()  # Promokod kiritish
    waiting_for_withdraw_amount = State()  # Pul yechish miqdori
    waiting_for_confirm_withdraw = State()  # Pul yechishni tasdiqlash


class AdminStates(StatesGroup):
    """Admin state'lari"""
    waiting_for_admin_id = State()  # Admin qo'shish uchun ID kiritish
    waiting_for_broadcast = State()  # Broadcast xabari kiritish
    waiting_for_channel_id = State()  # Kanal ID kiritish
    waiting_for_channel_name = State()  # Kanal nomi kiritish
    waiting_for_user_balance = State()  # Balansga qo'shish uchun user ID
    waiting_for_balance_amount = State()  # Balansga qo'shish miqdori
    waiting_for_delete_channel = State()  # Kanalni o'chirish uchun ID
    waiting_for_search_user = State()  # User qidirish uchun user ID
    waiting_for_block_user = State()  # User bloklash uchun ID
    waiting_for_unblock_user = State()  # User blockdan chiqarish uchun ID
    waiting_for_withdraw_user = State()  # Balansdan pul ayirish uchun user ID
    waiting_for_withdraw_user_amount = State()  # Balansdan ayirilacak miqdor
    waiting_for_block_user = State()  # Userni Blocklash uchun user ID kiritish-------
    waiting_for_unblock_user = State()  # Userni UnBlocklash uchun user ID kiritish-------
