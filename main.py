"""
🤖 PUL ISHLASH BOTI - ASOSIY FAYL
Telegram orqali referral tizimi va promokodlar
"""
import asyncio
import logging
from aiogram import Bot, Dispatcher, BaseMiddleware
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand, Message
from config import BOT_TOKEN, REQUIRED_CHANNELS, ADMIN_IDS
from handlers import start_handler, user_handlers, admin_handlers, callback_handlers
from database import db

# Logging sozlash
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SubscriptionCheckMiddleware(BaseMiddleware):
    """Obuna tekshirish middleware'i"""
    
    async def __call__(self, handler, event, data):
        """Har bir xabarda obuna tekshirish"""
        if isinstance(event, Message):
            user_id = event.from_user.id
            
            # Admin va /start komandasini skip qilish
            if event.text and event.text.startswith('/'):
                return await handler(event, data)
            
            # Admin bo'lsa, skip
            if user_id in ADMIN_IDS or db.is_admin(user_id):
                return await handler(event, data)
            
            # Obuna statusini tekshirish
            channels = db.get_all_channels()
            
            if channels:
                not_subscribed = []
                
                for channel in channels:
                    try:
                        member = await event.bot.get_chat_member(
                            channel['channel_id'], 
                            user_id
                        )
                        
                        if member.status not in ['member', 'administrator', 'creator']:
                            not_subscribed.append(channel)
                    except Exception as e:
                        not_subscribed.append(channel)
                
                if not_subscribed:
                    # Obuna bo'lmagan - xabar ko'rsatish va chiqish
                    from keyboards.user_keyboards import channels_keyboard
                    
                    await event.answer(
                        f"""
🔔 <b>Majburiy Obuna</b>

Iltimos, quyidagi kanallarga obuna bo'ling:
""",
                        reply_markup=channels_keyboard(not_subscribed)
                    )
                    return  # Handler'ni ishga tushmaydi
        
        return await handler(event, data)


async def set_default_commands(bot: Bot):
    """Default komandallarni sozlash"""
    commands = [
        BotCommand(command="start", description="Botni boshlash"),
        BotCommand(command="help", description="Yordam"),
        BotCommand(command="menu", description="Asosiy menyu"),
    ]
    await bot.set_my_commands(commands)


async def initialize_channels():
    """Config'dan kanallarni bazaga qo'shish"""
    # Avvalo barcha kanallarni o'chirish
    for channel in db.get_all_channels():
        db.remove_channel(channel['channel_id'])
    
    # Config'dan kanallarni qo'shish
    for channel in REQUIRED_CHANNELS:
        channel_id = channel.get('channel_id')
        channel_name = channel.get('channel_name')
        if channel_id and channel_name:
            db.add_channel(channel_id, channel_name)
            logger.info(f"✅ Kanal qo'shildi: {channel_name}")
        else:
            logger.warning(f"⚠️ Kanal ma'lumoti to'liq emas: {channel}")
    
    channels = db.get_all_channels()
    if channels:
        logger.info(f"📢 Jami {len(channels)} ta majburiy obuna kanali: {', '.join(c['channel_name'] for c in channels)}")
    else:
        logger.warning("⚠️ Majburiy obuna kanali to'g'ri sozlanmagan!")



async def main():
    """Bot asosiy funksiyasi"""
    
    # Bot va Dispatcher yaratish
    bot = Bot(token=BOT_TOKEN, parse_mode="HTML")
    
    # FSM storage'ni sozlash (xotira asosida)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    
    # Middleware qo'shish
    dp.message.middleware(SubscriptionCheckMiddleware())
    
    # Handlerlari ro'yxatga qo'shish
    dp.include_router(start_handler.router)
    dp.include_router(user_handlers.router)
    dp.include_router(admin_handlers.router)
    dp.include_router(callback_handlers.router)
    
    # Default komandallarni o'rnatish
    await set_default_commands(bot)
    
    # Kanallarni bazaga qo'shish
    await initialize_channels()
    
    # Webhookni o'chirish (agar faol bo'lsa)
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        logger.info("✅ Webhook o'chirildi")
    except Exception as e:
        logger.warning(f"Webhook o'chirishda xatolik: {e}")
    
    logger.info("🤖 Bot ishga tushmoqda...")
    
    try:
        # Polling boshlash
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
