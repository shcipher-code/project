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

from utils.misc_func.crypt_referral import encrypt_user_id

@userRouter.message(F.text=='Друзьям')
async def for_friends_handler(msg: Message, state: FSM):

    all_referrals = len(await db.get_all_referrers(msg.from_user.id))
    all_pay_referrals = await db.get_all_referral_payments(msg.from_user.id)

    amount_referrals = calc_all_referral_amount(all_pay_referrals)

    user = await db.get_user_info(msg.from_user.id)

    referral_procent = user['referal_precent']

    encrypt_id = encrypt_user_id(int(msg.from_user.id))

    me = await bot.get_me()
    username = me.username

    url = f'https://t.me/{username}?start={encrypt_id}'

    text = f'''
<tg-emoji emoji-id="5400319018441663703">👥</tg-emoji> <b>Друзьям</b>

<tg-emoji emoji-id="5400058842207771162">❇️</tg-emoji> Реферальный процент: <code>{referral_procent}%</code>
<tg-emoji emoji-id="5399927111265840345">📊</tg-emoji> Приглашено людей: <code>{all_referrals}</code>
<tg-emoji emoji-id="5400244917370909491">👛</tg-emoji> Всего заработано: <code>{amount_referrals}₽</code>

<tg-emoji emoji-id="5397694351042179030">🔗</tg-emoji> Реферальная ссылка: 
{url}
'''
    
    key = referral_key(url)

    return msg.answer(text, reply_markup=key)