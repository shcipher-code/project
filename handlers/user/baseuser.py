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

	
@userRouter.message(Command('start'))
@userRouter.message(F.text=='Главная')
async def startUser(msg: Message, state: FSM):
	await state.clear()

	user = await db.get_user_info(msg.from_user.id)

	media_string = (
		'<tg-emoji emoji-id="5206615520945666304">✈️</tg-emoji>',
		'<tg-emoji emoji-id="5203926742569352936">📹</tg-emoji>',
		'<tg-emoji emoji-id="5204340648567667702">🤖</tg-emoji>',
		'<tg-emoji emoji-id="5206563130934591444">💬</tg-emoji>',
		'<tg-emoji emoji-id="5206586100419690484">📸</tg-emoji>',
		'<tg-emoji emoji-id="5208783770760543317">🙂</tg-emoji>',
		'<tg-emoji emoji-id="5213089286496223818">🤖</tg-emoji>',
	)

	media_text = " ".join(media_string)

	text = f'''
<tg-emoji emoji-id="5397696567245301419">🛡</tg-emoji> <b>NoProblem — простой и технологичный VPN</b>

<tg-emoji emoji-id="5397918239097383138">👤</tg-emoji> <b>Ваш ID</b>: <code>{msg.from_user.id}</code>
<tg-emoji emoji-id="5400244917370909491">👛</tg-emoji> <b>Баланс</b>: <code>{user['balance']}₽</code>

<tg-emoji emoji-id="5397619811884756567">🔓</tg-emoji> <b>Верни привычный сёрфинг</b>
 <tg-emoji emoji-id="5791755057829514922">↘️</tg-emoji>{str(media_text)}

<tg-emoji emoji-id="5397824995357386776">↪️</tg-emoji> <b>Инструкции и частые вопросы</b>: <a href='https://t.me/noproblem_manuals'>перейти</a>
<tg-emoji emoji-id="5397824995357386776">↪️</tg-emoji> <b>Политика конфиденциальности</b>: <a href='https://telegra.ph/Politika-konfidencialnosti-04-01-26'>перейти</a>
<tg-emoji emoji-id="5397824995357386776">↪️</tg-emoji> <b>Пользовательское соглашение</b>: <a href='https://telegra.ph/Polzovatelskoe-soglashenie-04-01-19'>перейти</a>

<tg-emoji emoji-id="5397777454364388875">🔷</tg-emoji> <a href="t.me/noproblem_vpn">Канал</a> | <tg-emoji emoji-id="5397777454364388875">🔷</tg-emoji> <a href="t.me/noproblem_support_bot">Поддержка</a>
'''

	photo = FSInputFile('data/banner.jpg')

	return msg.answer_photo(photo, caption=text, reply_markup=mainKeyReply())

