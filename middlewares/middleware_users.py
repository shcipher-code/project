from aiogram import BaseMiddleware, Bot
from aiogram.types import User, TelegramObject, Message
from typing import Callable, Dict, Any, Awaitable

from utils.misc_func.otherfunc import clear_html
from data.config import db, ADMIN

from utils.misc_func.crypt_referral import decrypt_user_id


class ExistsUserMiddleware(BaseMiddleware):

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:

        this_user: User = data.get("event_from_user")

        # bot instance
        bot: Bot = data.get("bot")

        # media group skip
        if getattr(event, "media_group_id", None) is not None:
            return await handler(event, data)

        if not this_user.is_bot:
            await self.process_user(
                this_user=this_user,
                event=event,
                bot=bot
            )

        return await handler(event, data)

    async def process_user(
        self,
        this_user: User,
        event: TelegramObject,
        bot: Bot
    ):

        user_id = this_user.id
        user_name = clear_html(this_user.full_name) or ""
        user_login = this_user.username or ""

        referrer_id = None

        # был ли пользователь новым
        user_exists = await db.user_existence(user_id)

        # проверяем referral token
        if isinstance(event, Message):

            if event.text and event.text.startswith("/start"):

                args = event.text.split()

                # /start TOKEN
                if len(args) > 1:

                    referral_token = args[1]

                    try:

                        inviter_id = decrypt_user_id(
                            referral_token
                        )

                        # защита от self-referral
                        if inviter_id != user_id:
                            referrer_id = inviter_id

                    except Exception:
                        pass

        # добавление пользователя
        await db.add_user(
            user_id=user_id,
            username=user_login,
            full_name=user_name,
            referrer_id=str(referrer_id)
        )

        # уведомление пригласившему
        if (
            not user_exists
            and referrer_id is not None
        ):

            try:

                text = f"""
<tg-emoji emoji-id="5400056531515371651">⚡️</tg-emoji> <b>Новый реферал!</b>

<tg-emoji emoji-id="5397918239097383138">👤</tg-emoji> Имя: <code>{user_name}</code>
<tg-emoji emoji-id="5397694351042179030">🔗</tg-emoji> Username: @{user_login if user_login else 'нет'}
<tg-emoji emoji-id="5400058842207771162">❇️</tg-emoji> ID: <code>{user_id}</code>
"""

                await bot.send_message(
                    chat_id=referrer_id,
                    text=text
                )

            except Exception:
                pass

        # admin role
        if user_id in ADMIN:

            await db.update_user_role(
                int(user_id),
                'owner'
            )