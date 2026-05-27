from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware, Bot
from aiogram.types import Message, CallbackQuery, TelegramObject
from aiogram.enums import ChatMemberStatus
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError

from keyboards.inline.userinlinekey import subscribe_keyboard
from data.config import CHANNEL_ID, CHANNEL_LINK

from loguru import logger

class ChannelSubscriptionMiddleware(BaseMiddleware):
    def __init__(
        self,
        channel_id: int | str,
        channel_url: str,
    ) -> None:
        self.channel_id = channel_id
        self.channel_url = channel_url

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        bot: Bot = data["bot"]

        user_id = None
        text = None

        if isinstance(event, Message):
            user_id = event.from_user.id if event.from_user else None
            text = event.text or ""

        elif isinstance(event, CallbackQuery):
            user_id = event.from_user.id if event.from_user else None

        if not user_id:
            return await handler(event, data)

        is_subscribed = await self.is_user_subscribed(bot, user_id)
        if not is_subscribed:
            await self.answer_subscribe_required(event)
            return

        return await handler(event, data)

    async def is_user_subscribed(self, bot: Bot, user_id: int) -> bool:
        try:
            member = await bot.get_chat_member(
                chat_id=self.channel_id,
                user_id=user_id,
            )

            return member.status in {
                ChatMemberStatus.CREATOR,
                ChatMemberStatus.ADMINISTRATOR,
                ChatMemberStatus.MEMBER,
            }

        except (TelegramBadRequest, TelegramForbiddenError):
            return False


    async def answer_subscribe_required(self, event: TelegramObject) -> None:
        text = (
            "<tg-emoji emoji-id='5397824995357386776'>↪️</tg-emoji> Для использования бота нужно подписаться на наш канал.\n\n"
            "После подписки нажмите «<tg-emoji emoji-id='5400095177631097472'>👁</tg-emoji> Проверить подписку »."
        )

        if isinstance(event, Message):
            await event.answer(text, reply_markup=subscribe_keyboard(CHANNEL_LINK))

        elif isinstance(event, CallbackQuery):
            await event.answer("Сначала подпишитесь на канал", show_alert=True)

            # if event.message:
            #     await event.message.answer(text, reply_markup=subscribe_keyboard(CHANNEL_LINK))