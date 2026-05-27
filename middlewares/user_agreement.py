from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery, TelegramObject, LinkPreviewOptions

from keyboards.inline.userinlinekey import policy_accept_keyboard

from data.config import db


class DocumentsAcceptedMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:

        user_id = None
        text = ""

        if isinstance(event, Message):
            user_id = event.from_user.id if event.from_user else None
            text = event.text or ""

        elif isinstance(event, CallbackQuery):
            user_id = event.from_user.id if event.from_user else None

        if not user_id:
            return await handler(event, data)

        user = await db.get_user_info(user_id)

        if not user:
            return await handler(event, data)



        documents_accepted = user.get(
            "documents_accepted",
            False,
        )

        if isinstance(event, CallbackQuery):
            if event.data in ['accept_policies', 'check_subscription']:
                return await handler(event, data)

        if not documents_accepted:
            await self.answer_required(event)
            return

        return await handler(event, data)

    async def answer_required(
        self,
        event: TelegramObject,
    ) -> None:

        text = (
            "<tg-emoji emoji-id='5400133892466308631'>📖</tg-emoji> Перед использованием бота необходимо:\n\n"
            "<tg-emoji emoji-id='5397587028399384554'>⏺️</tg-emoji> Ознакомиться с политикой конфиденциальности: <a href='https://telegra.ph/Politika-konfidencialnosti-04-01-26'>перейти</a>\n"
            "<tg-emoji emoji-id='5397587028399384554'>⏺️</tg-emoji> Принять пользовательское соглашение: <a href='https://telegra.ph/Polzovatelskoe-soglashenie-04-01-19'>перейти</a>\n\n"
            "После ознакомления нажмите кнопку «<tg-emoji emoji-id='5397714704892194664'>✅</tg-emoji> Принять»."
        )

        if isinstance(event, Message):
            await event.answer(
                text,
                reply_markup=policy_accept_keyboard(),
                disable_web_page_preview=None, 
                link_preview_options=LinkPreviewOptions(is_disabled=True)
            )

        elif isinstance(event, CallbackQuery):
            await event.answer(
                "Сначала примите документы",
                show_alert=True,
            )

            # if event.message:
            #     await event.message.answer(
            #         text,
            #         reply_markup=policy_accept_keyboard(),
            #     )