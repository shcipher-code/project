from aiogram import Router, F
from aiogram.types import CallbackQuery

from loader import *
from data.config import db



@userRouter.callback_query(F.data == "accept_policies")
async def accept_documents_handler(
    call: CallbackQuery,
):
    await db.update_user_documents_accepted(
        user_id=call.from_user.id,
    )

    await call.answer(
        "✅ Документы успешно приняты",
        show_alert=True,
    )

    if call.message:
        return call.message.edit_text(
            "<tg-emoji emoji-id='5247185511440742878'>👍</tg-emoji> Теперь вы можете пользоваться ботом\nНажмите /start"
        )