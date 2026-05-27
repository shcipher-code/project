from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import *
from typing import Any, Dict, Union
from loader import *
from keyboards.reply.usermainkey import *
from keyboards.inline.userinlinekey import *
from loguru import logger

from utils.misc_func.messagefunc import *
from typing import *

from states.user_state import *
from data.config import CHANNEL_ID, CHANNEL_LINK


@userRouter.callback_query(F.data == "check_subscription")
async def check_subscription(callback: CallbackQuery, bot: Bot):
    member = await bot.get_chat_member(
        chat_id=CHANNEL_ID,
        user_id=callback.from_user.id,
    )

    if member.status in {
        ChatMemberStatus.CREATOR,
        ChatMemberStatus.ADMINISTRATOR,
        ChatMemberStatus.MEMBER,
    }:
        await callback.answer()

        user = await db.get_user_info(callback.from_user.id)

        documents_accepted = user.get(
            "documents_accepted",
            False,
        )

        if not documents_accepted:
            text = (
                "<tg-emoji emoji-id='5400133892466308631'>📖</tg-emoji> Перед использованием бота необходимо:\n\n"
                "<tg-emoji emoji-id='5397587028399384554'>⏺️</tg-emoji> Ознакомиться с политикой конфиденциальности: <a href='https://telegra.ph/Politika-konfidencialnosti-04-01-26'>перейти</a>\n"
                "<tg-emoji emoji-id='5397587028399384554'>⏺️</tg-emoji> Принять пользовательское соглашение: <a href='https://telegra.ph/Polzovatelskoe-soglashenie-04-01-19'>перейти</a>\n\n"
                "После ознакомления нажмите кнопку «<tg-emoji emoji-id='5397714704892194664'>✅</tg-emoji> Принять»."
            )
            key = policy_accept_keyboard()

        else:
            text = f'''
"<tg-emoji emoji-id='5247185511440742878'>👍</tg-emoji> Теперь вы можете пользоваться ботом\nНажмите /start"
'''
            key = None

        return callback.message.edit_text(text, reply_markup=key, disable_web_page_preview=None, link_preview_options=LinkPreviewOptions(is_disabled=True))
        
    else:
        await callback.answer(
            "Вы ещё не подписались на канал",
            show_alert=True,
        )