from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command
from aiogram.types import *

from utils.misc_func.bot_models import *
from utils.misc_func.otherfunc import *

from keyboards.reply.adminkey import *
from keyboards.inline.adminkeyinline import *

from loader import *
from states.admin_state import ED

from states.admin_state import *

import re
import subprocess

from middlewares.album import *

import random
import string

#================ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ====================

def reboot_system():
	try:
		subprocess.run(['sudo', 'reboot'], check=True, capture_output=True, text=True)
		return "Сервер перезагружается..."
	except subprocess.CalledProcessError as e:
		return f"Ошибка при перезагрузке: {e.stderr}"
	except FileNotFoundError:
		return "Команда 'reboot' не найдена."
		

@adminRouter.callback_query(F.data == 'adminmenu')
async def adminMenu(call: CallbackQuery, state: FSMContext, bot: Bot):

	await state.clear()
	await call.message.delete()

	text = f'''
<b>{call.from_user.first_name}, добро пожаловать в панель администратора!</b>

<i>Воспользуйтесь кнопками ниже 👇🏻</i>'''

	await bot.send_message(call.from_user.id, text, reply_markup=kbMainAdmin())
	
#================ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ====================





#================ХЭНДЛЕРЫ==================

	
# @adminRouter.message(F.text=='↩️ Назад')
@adminRouter.message(Command('admin'))
@adminRouter.message(F.text=='💻 Админ панель')
async def startAdmin(msg: Message, state: FSMContext):

	await state.clear()
	
	text = f'''
<b>{msg.from_user.first_name}, добро пожаловать в панель администратора!</b>

<i>Воспользуйтесь копками ниже 👇🏻</i>'''

	await msg.answer(text, reply_markup=kbMainAdmin())

@adminRouter.message(F.text=='/reload')
async def reloadServerFunc(msg: Message, state: FSMContext):

	reboot = reboot_system()

	return msg.answer(reboot)

