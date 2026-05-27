from aiogram import Bot, Dispatcher, F, Router
from aiogram.types import *

from utils.misc_func.bot_models import *
from utils.misc_func.otherfunc import *

from keyboards.reply.adminkey import *
from keyboards.inline.adminkeyinline import *

from loader import *
from states.admin_state import *

import random
import string
from data.config import db
from aiogram.exceptions import TelegramBadRequest
from utils.misc_func.otherfunc import generate_short_uuid
from data.config import ROLES
from datetime import datetime, timedelta


@adminRouter.message(F.text=='👤 Пользователи')
async def infoSearchUser(msg: Message, state: FSM):

	text = f'''
<b>👤 Пользователи</b>

Что бы найти пользователя воспользуйтесь кнопкой ниже и начните вводить информацию о пользователе, например его ID, имя или юзернейм в любом регистре.

Альтернативный метод:

<code>/user USER_ID</code>

В место USER_ID вставьте ID пользователя и отправьте боту.
'''
	
	return msg.answer(text, reply_markup=searchUserKey)



@adminRouter.inline_query(F.query.startswith('user '))
async def inlineQueryFunc(query: InlineQuery, state: FSM):
	
	user_params = query.query.replace('user ', '').replace('@', '')

	worker = await db.get_user_info(query.from_user.id)

	if worker['role'] in ['admin', 'owner']:
		users_list = await db.get_all_users()

	if worker['role'] == 'provider':
		users_list = await db.get_provider_users(worker['connect_chat_id'])

	return_list = []

	for item in users_list:
		if str(user_params).lower() in str(item['full_name']).lower() or str(user_params).lower() in str(item['_id']).lower():
			
			add = InlineQueryResultArticle(
				id=generate_short_uuid(),
				title=f"{item['full_name']} ({item['_id']})",
				input_message_content=InputTextMessageContent(message_text=f"/user {item['_id']}"))

			return_list.append(add)

	await query.answer(results=return_list, cache_time=1)



@adminRouter.message(F.text.startswith('/user '))
async def openUserMessageFunc(msg: Message, state: FSM):

	user_id = int(msg.text.replace('/user ', ''))

	worker = await db.get_user_info(msg.from_user.id)
	user = await db.get_user_info(user_id)

	if user['role'] in ['provider']:

		if str(worker['connect_chat_id']) != str(user['connect_chat_id']):
			return msg.reply('⚠️ Пользователь не найден')

	create_at: datetime = user['created_at']
	formatted_date = create_at.strftime("%Y-%m-%d %H:%M")


	text = f'''
👤 Пользователь: <code>{user['full_name']}</code>
👤 Юзернейм: @{user['username']}
🆔: <code>{user_id}</code>

⏳ Дата регистрации: <code>{formatted_date}</code>

🔐 Роль: <code>{ROLES[user['role']]}</code>
💸 Процент: <code>{user['procent_work']}%</code>
💸 Выплата в: <code>{user['pay_in']}</code>

💳 Реквизиты: 
{'отсутсвуют' if user['requisits'] is None else user['requisits']}

{f"💭 Подключен к чату: {"нет" if await db.get_chat_info(user['connect_chat_id']) == None else (await db.get_chat_info(user['connect_chat_id']))['chat_name']}" if worker['role'] == 'user' else ''}
'''
	
	return msg.answer(text, reply_markup=userOptions(worker['role'], user_id))
	


@adminRouter.callback_query(F.data.startswith('openuser_'))
async def openUserCallbackQueryFunc(call: CallbackQuery, state: FSM):

	user_id = int(call.data.replace('openuser_', ''))

	worker = await db.get_user_info(call.from_user.id)
	user = await db.get_user_info(user_id)

	if user['role'] in ['provider']:

		if str(worker['connect_chat_id']) != str(user['connect_chat_id']):
			return call.answer('⚠️ Пользователь не найден', True)

	create_at: datetime = user['created_at']
	formatted_date = create_at.strftime("%Y-%m-%d %H:%M")

	text = f'''
👤 Пользователь: <code>{user['full_name']}</code>
🆔: <code>{user_id}</code>

⏳ Дата регистрации: <code>{formatted_date}</code>

🔐 Роль: <code>{ROLES[user['role']]}</code>
💸 Процент: <code>{user['procent_work']}%</code>
💸 Выплата в: <code>{user['pay_in']}</code>

💳 Реквизиты: 
{'отсутсвуют' if user['requisits'] is None else user['requisits']}

{f"💭 Подключен к чату: {"нет" if await db.get_chat_info(user['connect_chat_id']) == None else (await db.get_chat_info(user['connect_chat_id']))['chat_name']}" if worker['role'] == 'user' else ''}
'''
	
	return call.message.edit_text(text, reply_markup=userOptions(worker['role'], user_id))





@adminRouter.callback_query(F.data.startswith('set_role_'))
async def serRoleFunc(call: CallbackQuery, state: FSM):

	user_id = int(call.data.replace('set_role_', ''))

	user = await db.get_user_info(user_id)

	text = f'''
🔐 Смена роли для пользователя <code>{user['full_name']}</code> ({user['_id']})

👤 В настоящий момент роль: <code>{ROLES[user['role']]}</code>

🔄 Что бы сменить роль выберите одну из тех что предоставлена ниже:
'''
	
	return call.message.edit_text(text, reply_markup=setRoleKey(user_id))


@adminRouter.callback_query(F.data.startswith('updrole_'))
async def updateRoleFunc(call: CallbackQuery, state: FSM):

	_, user_id, role = call.data.split('_')

	user_update = await db.update_user_role(int(user_id), role)

	await call.answer('✅ Роль успешно изменена')

	text = f'''
🔐 Смена роли для пользователя <code>{user_update['full_name']}</code> ({user_update['_id']})

👤 В настоящий момент роль: <code>{ROLES[user_update['role']]}</code>

🔄 Что бы сменить роль выберите одну из тех что предоставлена ниже:
'''
	
	return call.message.edit_text(text, reply_markup=setRoleKey(user_id))


@adminRouter.callback_query(F.data.startswith('set_workchat_user_'))
async def setWorkChatUserFunc(call: CallbackQuery, state: FSM):

	user_id = int(call.data.replace('set_workchat_user_', ''))

	user = await db.get_user_info(user_id)

	text = f'''
<b>💭 Подключение чата с опрераторами к пользоватею</b>

👤 Пользователь: {user['full_name']} (<code>{user['_id']}</code>)
💭 Подключенный чат: <code>{'нету' if await db.get_chat_info(user['connect_chat_id']) is None else (await db.get_chat_info(user['connect_chat_id'])).get('chat_name')}</code>

<i>Что бы задать чат просто выберите его из списка ниже 👇</i>
'''
	chats:list = await db.get_all_chats_admin(True)
	chats.reverse()
	
	return call.message.reply(text, reply_markup=chatsProviderKey(chats[0:5], 0, len(chats[:5]), len(chats), 'setchat_', {'user_id': user_id}))


@adminRouter.callback_query(F.data.startswith('list_setchat_back_'))
async def listSetChatBackFunc(call: CallbackQuery, state: FSM):

	await state.clear()

	_, _, _, step, user_id = call.data.split('_')
	step = int(step)

	chats:list = await db.get_all_chats_admin(True)
	chats.reverse()
	
	if step == 0:
		return call.answer('Это последняя страница', True)
		
	else:
		key = chatsProviderKey(chats[step-5:step], step-5, len(chats[:step]), len(chats), 'setchat_', {'user_id': user_id})
		
		return call.message.edit_reply_markup(reply_markup=key)
	

@adminRouter.callback_query(F.data.startswith('list_setchat_next_'))
async def listSetChatNextFunc(call: CallbackQuery, state: FSM):

	await state.clear()

	_, _, _, step, user_id = call.data.split('_')
	step = int(step)

	chats:list = await db.get_all_chats_admin(True)
	chats.reverse()
	
	if step == 0:
		return call.answer('Это последняя страница', True)
		
	else:
		key = chatsProviderKey(chats[step:step+5], step, len(chats[:step+5]), len(chats), 'setchat_', {'user_id': user_id})
		
		return call.message.edit_reply_markup(reply_markup=key)
	

@adminRouter.callback_query(F.data.startswith('setchat_'))
async def setWorkChatUserCallbackQueryFunc(call: CallbackQuery, state: FSM):

	_, chat_uniq_id, user_id = call.data.split('_')

	logger.info(chat_uniq_id)
	logger.info(user_id)

	chatInfo = await db.get_chat_info_uniq_id(int(chat_uniq_id))
	logger.info(chatInfo)
	user = await db.get_user_info(int(user_id))

	create_at: datetime = user['created_at']
	formatted_date = create_at.strftime("%Y-%m-%d %H:%M")

	try:
		topic = await bot.create_forum_topic(chatInfo['chat_id'], name=f"👤 {user['full_name']} | {user_id}")

		text = f'''
👤 Пользователь: <code>{user['full_name']}</code>
👤 Юзернейм: @{user['username']}
🆔: <code>{user_id}</code>

⏳ Дата регистрации: <code>{formatted_date}</code>

🔐 Роль: <code>{ROLES[user['role']]}</code>
💸 Процент: <code>{user['procent_work']}%</code>
💸 Выплата в: <code>{user['pay_in']}</code>

💳 Реквизиты: 
{'отсутсвуют' if user['requisits'] is None else user['requisits']}

⚙️ Команды, которые работают в этой теме:

<code>/procent 10</code> — <i>поставить процент 10, в место 10 ставьте нужный вам процент</i>
<code>/req реквизиты</code> — <i>в место слова "реквизиты" ставьте нужные вам реквизиты</i>
/stata — <i>статистика за сегодня</i>

'''
		sendMessage = await bot.send_message(chatInfo['chat_id'], text, message_thread_id=topic.message_thread_id, reply_markup=userProfileInThreadKey())

		await bot.pin_chat_message(chatInfo['chat_id'], sendMessage.message_id)

		user = await db.update_connect_chat_clent(int(user_id), int(chatInfo['chat_id']), int(topic.message_thread_id))

		textAdmin = f'''
<b>💭 Подключение чата с опрераторами к пользоватею</b>

👤 Пользователь: {user['full_name']} (<code>{user['_id']}</code>)
💭 Подключенный чат: <code>{'нету' if await db.get_chat_info(user['connect_chat_id']) is None else (await db.get_chat_info(user['connect_chat_id'])).get('chat_name')}</code>

<i>Что бы задать чат просто выберите его из списка ниже 👇</i>
'''
		
		chats:list = await db.get_all_chats_admin(True)
		chats.reverse()
	
		await call.message.edit_text(textAdmin, reply_markup=chatsProviderKey(chats[0:5], 0, len(chats[:5]), len(chats), 'setchat_', {'user_id': user_id}))

		return call.answer('✅ Чат успешно изменен', True)

	except TelegramBadRequest as e:
		logger.error(e.message)

		if e.message == 'Bad Request: the chat is not a forum':
			await call.answer('Включите темы в чате', True)

		elif e.message == 'Bad Request: not enough rights to create a topic':
			await call.answer('Выдайте боту право cоздавать темы', True)

		elif e.message == 'Bad Request: message is not modified: specified new message content and reply markup are exactly the same as a current content and reply markup of the message':
			await call.answer('✅ Чат обновлен', True)


		else:
			await call.answer('Кажется, что вы либо не добавили бота в чат, либо не передали все права боту.', True)

	except Exception as e:
		logger.exception(e)
		await call.answer('⚠️ Произошла ошибка', True)

	
@adminRouter.callback_query(F.data.startswith('setcoin_'))
async def setcoinUserFunc(call: CallbackQuery, state: FSM):

	user_id = int(call.data.replace('setcoin_', ''))

	user = await db.get_user_info(user_id)

	text = f'''
👤 Пользователь: {user['full_name']} (<code>{user['_id']}</code>)

Сейчас выплата производится в: <code>{user['pay_in']}</code>

Что бы сменить валюту выплаты воспользуйтесь кнопками ниже 👇
'''
	
	return call.message.edit_text(text, reply_markup=setCoinUserKey(user_id))


@adminRouter.callback_query(F.data.startswith('coinset_'))
async def setcoinUserFunc(call: CallbackQuery, state: FSM):

	_, coin, user_id = call.data.split('_')

	user = await db.update_pay_in_user(int(user_id), coin)

	text = f'''
👤 Пользователь: {user['full_name']} (<code>{user['_id']}</code>)

Сейчас выплата производится в: <code>{user['pay_in']}</code>

Что бы сменить валюту выплаты воспользуйтесь кнопками ниже 👇
'''
	await call.message.edit_text(text, reply_markup=setCoinUserKey(call.from_user.id))

	return call.answer('✅ Метод выплаты успешно изменен', True)


@adminRouter.callback_query(F.data.startswith('set_procent_'))
async def setProcentUserFunc(call: CallbackQuery, state: FSM):

	user_id = int(call.data.replace('set_procent_', ''))

	user = await db.get_user_info(user_id)

	await state.update_data(user_id=user_id)
	await state.set_state(setProcentUser.procent)

	text = f'''
💸 Введите новый процент для пользователя {user['full_name']} (<code>{user_id}</code>)
'''
	return call.message.edit_text(text, reply_markup=backFunKey(f'openuser_{user_id}'))


@adminRouter.message(setProcentUser.procent)
async def updateProcentUser(msg: Message, state: FSM):

	user_id = int((await state.get_data())['user_id'])

	user = await db.get_user_info(user_id)

	try:
		percent = int(msg.text)

		await db.update_user_procent(user_id, percent)

		return msg.answer(f'✅ Успешно установлен процент работы {percent}% для пользователя <code>{user["full_name"]}</code> (<code>{user["_id"]}</code>)', reply_markup=backFunKey(f'openuser_{user_id}'))

	except Exception as e:
		logger.error(e)
		await state.set_state(setProcentUser.procent)
		return msg.reply('Некорректныый ввод. Введите целое число или отмените действие по кнопке ниже', reply_markup=backFunKey(f'openuser_{user_id}'))





@adminRouter.callback_query(F.data.startswith('set_requisits_'))
async def setRequisitsUserFunc(call: CallbackQuery, state: FSM):

	user_id = int(call.data.replace('set_requisits_', ''))

	user = await db.get_user_info(user_id)

	await state.update_data(user_id=user_id)
	await state.set_state(setRequisitsUser.req)

	text = f'''
💳 Введите новые реквизиты пользователя {user['full_name']} (<code>{user_id}</code>)
'''
	return call.message.edit_text(text, reply_markup=backFunKey(f'openuser_{user_id}'))


@adminRouter.message(setRequisitsUser.req)
async def updateRequistsUser(msg: Message, state: FSM):

	user_id = int((await state.get_data())['user_id'])

	user = await db.get_user_info(user_id)

	try:
		req = msg.text

		await db.update_user_requisits(user_id, req)

		return msg.answer(f'✅ Успешно установлены новые реквизиты для пользователя <code>{user["full_name"]}</code> (<code>{user["_id"]}</code>)', reply_markup=backFunKey(f'openuser_{user_id}'))

	except Exception as e:
		logger.error(e)
		await state.set_state(setProcentUser.procent)
		return msg.reply('Что то пошло не так... Попробуйте снова или отмените действие по кнопке ниже', reply_markup=backFunKey(f'openuser_{user_id}'))


@adminRouter.callback_query(F.data.startswith('seeworkmode_'))
async def seeworkmode_Func(call: CallbackQuery, state: FSM):

	user_id = int(call.data.replace('seeworkmode_', ''))

	user = await db.get_user_info(user_id)

	status = user['work_status']

	if status == False:
		text = '🔴 выключен'

	else:
		text = '✅ включен'

	text = f'''
<b>💻 Рабочий режим</b>

<i>Что бы начать вести работу санчала нужно включить рабочий режим</i>
💻 Сейчас статус рабочего режима: {text}
'''

	return call.message.edit_text(text, reply_markup=swithcWorkModeAdminKey(user['_id'], user['work_status']))


@adminRouter.callback_query(F.data.startswith('aworkmode_'))
async def aworkmode_Func(call: CallbackQuery, state: FSM):

	_, status, user_id = call.data.split('_')

	status_int = int(call.data.split('_')[1])

	if status_int == 1:
		status = True

	else:
		status = False

	await db.update_work_status(int(user_id), status)

	user = await db.get_user_info(int(user_id))

	provider = await db.get_user_info(call.from_user.id)

	if status == False:
		text = '🔴 выключен'

		payments = await db.get_success_transactions_user(user['_id'])

		data = {'client_amount_ltc': sum(payment['crypto_amount_ltc'] for payment in payments), 
			'client_amount_btc': sum(payment['crypto_amount_btc'] for payment in payments),
			'provider_clear_amount': sum(payment['clear_amount'] for payment in payments),
			'amount_fiat': sum(payment['amount'] for payment in payments),}

		text_provider = f'''
Рабочий день окончен

Пользователь: {user['full_name']} (<code>{user['_id']}</code>)

Всего получили: <code>{data['amount_fiat']}</code>
Чистая прибыль: <code>{round(float(data['amount_fiat']) - float(data['provider_clear_amount']), 0)}</code>

Сумма для пользователя в крипте:

BTC: <code>{data['client_amount_btc']}</code>
LTC: <code>{data['client_amount_ltc']}</code>

Выплата в: {user['pay_in']}
'''

		await bot.send_message(chat_id=int(provider['connect_chat_id']), text=text_provider, message_thread_id=provider['thread_id'])

		await call.message.reply(text_provider)

		text_client = f'''
Рабочий день окончен

Ваша доля:

BTC: <code>{data['client_amount_btc']}</code>
LTC: <code>{data['client_amount_ltc']}</code>

Выплата производится в: {user['pay_in']}
'''
		await bot.send_message(user['chat_id'], text_client)

		await db.update_pay_status(int(user['_id']))
		

	else:
		text = '✅ включен'
		textUser = f'''
✅ Оператор начал рабочий день, вы можете отправлять суммы
'''
		await bot.send_message(user['_id'], textUser)


	text = f'''
<b>💻 Рабочий режим</b>

<i>Что бы начать вести работу санчала нужно включить рабочий режим</i>
💻 Сейчас статус рабочего режима: {text}
'''
	
	return call.message.edit_text(text, reply_markup=swithcWorkModeAdminKey(user['_id'], user['work_status']))
