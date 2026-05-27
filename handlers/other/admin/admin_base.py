from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command
from aiogram.types import *

from utils.bot_database import BotDB
from utils.misc_func.bot_models import *
from utils.misc_func.otherfunc import *

from keyboards.reply.adminkey import *
from keyboards.inline.adminkeyinline import *

from loader import *
from states.admin_state import ED

from states.admin_state import *

import re
import subprocess

from services.api_bitcart import getBalanceBitCart

def reboot_system():
    try:
        subprocess.run(['sudo', 'reboot'], check=True, capture_output=True, text=True)
        return "Сервер перезагружается..."
    except subprocess.CalledProcessError as e:
        return f"Ошибка при перезагрузке: {e.stderr}"
    except FileNotFoundError:
        return "Команда 'reboot' не найдена."

def check_format_keys(text):
	'''Проверка формата кнопок'''
	pattern = r'.*https?://[^ ]+' # Шаблон для проверки

	if re.match(pattern, text):
		return True
	else:
		return False


def find_link(text):
	'''Поиск ссылки в тексте'''
	link = re.search(r'http[s]?:\/\/(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', text)
	if link:
		return link.group()
	return None


async def editPostFunc(upd: Union[Message, CallbackQuery], bot: Bot, data: Union[dict]):

	spamm = data['step_']

	if spamm == 5:
		spam_=True
	else:
		spam_ = None

	await viewPostFunc(upd.from_user.id, upd.from_user.first_name, bot, data['text'], data['media'], data['keyboard'])

	if data['media']!=None:

		media_list = data['media'].split('/n')

		if len(media_list) > 1: 
			type_key = 'pv'

		else:
		
			media_type = media_list[0].split('|')[0]

			if media_type in ['VOICE', 'VIDEO_NOTE']:
				type_key = 'vv'
			
			elif media_type in ['PHOTO', 'VIDEO']:
				type_key = 'pv'

			else:
				type_key = 't'
		
	else:
		type_key = 't'

	anText = f'''
Настройте дизайн поста. Когда все будет готово, нажмите на кнопку <b>{"Продолжить"if spam_ == True else "Сохранить"}</b>.
'''

	if data['keyboard'] == []:
		kk = False
	else:
		kk = True

	media_list = str(data['media']).split('/n')

	if len(media_list) > 1:
		url_btn = False
	else:
		url_btn = True

	try:	
		await upd.message.answer(anText, reply_markup=editPostFuncKey(type_key, spam_, kk, url_btn))

	except:
		await upd.answer(anText, reply_markup=editPostFuncKey(type_key, spam_, kk, url_btn))

async def viewPostFunc(user_id: int, name_user: str, bot: Bot, text: str = None, media: str = None, keyboards: str = None):

	print(text)
	print(f'залупа: {text}')

	if media is not None:
		media_list = media.split('/n')

		logger.warning(media_list)

		if len(media_list) > 1:
			print('больше 1')
			mediaGroup = await createMediaGroup(media_list, text)	

			await bot.send_media_group(chat_id=user_id, media=mediaGroup.build())			

		else:
			print('ментше 1')

			type_, file_id = media_list[0].split('|')

			if text == '' or text == None or text=='None':
				text=None

			else:
				text = str(text).format(name=name_user)


			match type_:
				case 'PHOTO':
					await bot.send_photo(user_id, file_id, caption=text, reply_markup=postKey(keyboards), parse_mode='HTML')
				
				case 'VIDEO':
					await bot.send_video(user_id, file_id, caption=text, reply_markup=postKey(keyboards), parse_mode='HTML')
				
				case 'ANIMATION':
					await bot.send_animation(user_id, file_id, caption=text, reply_markup=postKey(keyboards), parse_mode='HTML')
				
				case 'VIDEO_NOTE':
					await bot.send_video_note(user_id, file_id, reply_markup=postKey(keyboards))

				case 'VOICE':
					await bot.send_voice(user_id, file_id, caption=text, reply_markup=postKey(keyboards))

	else:
		if text == '' or text == None:
			text='None'
		await bot.send_message(user_id, str(text).format(name=name_user), reply_markup=postKey(keyboards), parse_mode='HTML')
	



async def getMediaInfo(msg: Message, bot: Bot):

	if str(msg.content_type) == 'ContentType.VIDEO':
		type_ = 'VIDEO'
		document_id = msg.video.file_id
		type_key = 'pv'


	elif str(msg.content_type) == 'ContentType.PHOTO':
		type_ = 'PHOTO'
		document_id = msg.photo[-1].file_id
		type_key = 'pv'

		
	elif str(msg.content_type) == 'ContentType.VIDEO_NOTE':
		type_ = 'VIDEO_NOTE'
		document_id = msg.video_note.file_id
		type_key = 'vv'

		
	elif str(msg.content_type) == 'ContentType.VOICE':
		type_ = 'VOICE'
		document_id = msg.voice.file_id
		type_key = 'vv'

	file_info = await bot.get_file(document_id)
	file_id = file_info.file_id

	return {'type_': type_, 'file_id': file_id, 'type_key': type_key}
		

@adminRouter.callback_query(F.data == 'adminmenu')
async def adminMenu(call: CallbackQuery, state: FSM, bot: Bot):

	await state.clear()

	await call.message.delete()

	text = f'''
<b>{call.from_user.first_name}, добро пожаловать в панель администратора!</b>

<i>Воспользуйтесь кнопками ниже 👇🏻</i>'''

	await bot.send_message(call.from_user.id, text, reply_markup=kbMainAdmin)
	
	
# @adminRouter.message(F.text=='↩️ Назад')
@adminRouter.message(Command('admin'))
async def startAdmin(msg: Message, state: FSM):
	logger.info('eopfkw')
	await state.clear()
	
	text = f'''
<b>{msg.from_user.first_name}, добро пожаловать в панель администратора!</b>

<i>Воспользуйтесь копками ниже 👇🏻</i>'''

	await msg.answer(text, reply_markup=keyReplayAdmin)

@adminRouter.message(F.text=='/reload')
async def reloadServerFunc(msg: Message, state: FSM):

	reboot = reboot_system()

	return msg.answer(reboot)

@adminRouter.message(F.text=='👛 Балансы')
async def getBalancesFunc(msg: Message, state: FSM):

	await state.clear()


	try:
		balances = await getBalanceBitCart()

		text = '<b>👛 Балансы BitCart</b>\n\nДанные предоставлены в формате\n<code>Имя кошелька: баланс</code>\n\n'

		for item in balances['response']:
			text += f'<b>{item["name"]}</b>: <code>{item["balance"]}</code>\n'

		return msg.answer(text)

	except Exception as e:
		logger.error(e)

		return msg.answer(f'Ошибка получения балансов BitCart, ошибка: <code>{e}</code>')
	

@adminRouter.message(F.text=='💻 Админ панель')
async def getPanelFUnc(msg: Message, state: FSM):

	await state.clear()


	text = f'''
<b>💻 Админ панель</b>

В данном разделе находятся основные разделы для управления обменником

<i>Для взаимодействия с ботом используйте кнопки ниже 👇</i>'''

	return msg.answer(text, reply_markup=adminPanelWeb)


@adminRouter.message(F.text=='⚙️ Настройки')
async def settingsOpenFunc(msg: Message, state: FSM):

	await state.clear()

	text = f'''
<b>⚙️ Настройки</b>

Здесь вы можете изменить контакты, правила и привязать чат

<i>Для взаимодействия с ботом используйте кнопки ниже 👇🏻</i>'''

	await msg.answer(text, reply_markup=settingsInlineKey)

@adminRouter.callback_query(F.data=='backmm')
async def mailerMainFuncCall(call: CallbackQuery, state: FSM):

	await state.clear()


	return call.message.answer('📄 Хотите создать новый пост или посмотреть контент план?', reply_markup=spamSelectKey)


@adminRouter.message(F.text=='📢 Рассылка')
async def mailerMainFunc(msg: Message, state: FSM):

	await state.clear()

	return msg.answer('📄 Хотите создать новый пост или посмотреть контент план?', reply_markup=spamSelectKey)


@adminRouter.callback_query(F.data.startswith('editpost_'))
async def editpost_Func(call: CallbackQuery, state: FSM, bot: Bot):

	id_ = call.data.split('_')[1]

	await state.set_state(ED.step_)
	await state.update_data(step_=int(id_))

	await state.set_state(ED.post)

	id_ = int(id_)

	if id_ == 5:
		text = f'''
Отправьте боту то, что хотите опубликовать

Это может быть: <b>текст, фотография, видео, кружок, голосовое сообщение</b>
		'''

	else:

		text = f'''
Отправьте боту то, что хотите опубликовать

Это может быть: <b>текст, фотография, видео, кружок, голосовое сообщение</b>
	'''

	await call.message.answer(text, reply_markup=backToeePostKey(id_))
	


@adminRouter.message(F.content_type.in_({'video_note', 'video', 'photo', 'voice', 'text'}), ED.post)
async def postMessageFunc(msg: Message, bot: Bot, state: FSM, album: List[Message] = None):

	text = 'None'
	logger.info(f'TEXT: {text}')

	logger.info(album)

	if str(msg.content_type) == 'ContentType.TEXT':
		await state.set_state(ED.media)
		await state.update_data(media=None)

		text = msg.html_text

		await state.set_state(ED.text)
		await state.update_data(text=text)
		type_key = 't'

	else:
		if album is None:
			text = msg.html_text

			mediaInfo = await getMediaInfo(msg, bot)

			await state.set_state(ED.media)
			await state.update_data(media=f'{mediaInfo["type_"]}|{mediaInfo["file_id"]}')

			await state.set_state(ED.text)
			await state.update_data(text=text)

			type_key = mediaInfo['type_key']

		else:

			mediaList = ''

			for m in album:
				mediaInfo = await getMediaInfo(m, bot)

				if m == album[-1]:
					mediaList += f'{mediaInfo["type_"]}|{mediaInfo["file_id"]}'

				else:
					mediaList += f'{mediaInfo["type_"]}|{mediaInfo["file_id"]}/n'

			type_key = 'pv'

			await state.set_state(ED.media)
			await state.update_data(media=mediaList)

			await state.set_state(ED.text)
			await state.update_data(text='None')

	await state.set_state(ED.keyboard)
	await state.update_data(keyboard=[])

	data = await state.get_data()
	spamm = data['step_']

	if spamm == 5:
		spam_=True
	else:
		spam_ = None


	await viewPostFunc(msg.from_user.id, msg.from_user.first_name, bot, text, data['media'], keyboards=data['keyboard'])

	anText = f'''
Вы можете отредактировать пост. Когда закончите редактирование нажмите на кнопку <b>{"Продолжить"if spam_ == True else "Сохранить"}</b>.
'''

	if data['keyboard'] == []:
		kk = False
	else:
		kk = True

	media_list = str(data['media']).split('/n')

	if len(media_list) > 1:
		url_btn = False
	else:
		url_btn = True

	await msg.answer(anText, reply_markup=editPostFuncKey(type_key, spam_, kk, url_btn))
	

@adminRouter.callback_query(F.data=='viewmpost')
async def viewmpostFunc(call: CallbackQuery, state: FSM, bot: Bot):

	data = await state.get_data()

	spamm = data['step_']

	if spamm == 5:
		spam_=True
	else:
		spam_ = None

	await viewPostFunc(call.from_user.id, call.from_user.first_name, bot, data['text'], data['media'], data['keyboard'])


	if data['media']!=None:

		media_list = data['media'].split('/n')

		if len(media_list) > 1: 
			type_key = 'pv'

		else:
		
			media_type = media_list[0].split('|')[0]

			if media_type in ['VOICE', 'VIDEO_NOTE']:
				type_key = 'vv'
			
			elif media_type in ['PHOTO', 'VIDEO']:
				type_key = 'pv'

			else:
				type_key = 't'
		
	else:
		type_key = 't'

	anText = f'''
Вы можете отредактировать пост. Когда закончите редактирование нажмите на кнопку  <b>{"Продолжить"if spam_ == True else "Сохранить"}</b>.
'''

	if data['keyboard'] == []:
		kk = False
	else:
		kk = True

	media_list = str(data['media']).split('/n')

	if len(media_list) > 1:
		url_btn = False
	else:
		url_btn = True

	await call.message.answer(anText, reply_markup=editPostFuncKey(type_key, spam_, kk, url_btn))


@adminRouter.callback_query(F.data=='deltext', ED.text)
async def eirgjeorigjFunc(call: CallbackQuery, state: FSM, bot: Bot):
	await state.update_data(text='')

	data = await state.get_data()

	await editPostFunc(call, bot, data)



@adminRouter.callback_query(F.data.startswith('editp_'))
async def editp_Func(call: CallbackQuery, state: FSM, bot: Bot):

	_, content = call.data.split('_')

	data = await state.get_data()

	match content:
		case 'text':
			text = f'Отправьте текст боту'
			await state.set_state(ED.text)
			if data['text'] != '' and data['text'] != None:
				if len(str(data['media'])) > 10:
					type_key = 'text'
				else:
					type_key = 'None'
				
			else:
				type_key = 'None'


		
		case 'media':
			text = f'Отправьте фото, видео, кружок или голосовое сообщение боту'


			await state.set_state(ED.media)

			type_key = 'media'

			media_list = str(data['media']).split('/n')
			print(str(data['media']))
			logger.info('EDIT MEDIA')

			if len(str(data['media'])) > 10:
				hhh = False
			else:
				hhh = True

			logger.info('EDIT MEDIA')
			

			if len(media_list) > 1:
				url_btn = False
			else:
				url_btn = True

			return call.message.edit_text(text, reply_markup=backTypeView(type_key, hhh))


		case 'key':
			text = f'''
Отправьте боту имя и ссылку на кнопку через пробел. Например:

Telegram https://telegram.org

Если хотите добавить несколько кнопок в одном ряду разделите их знаком "|". Если хотите сделать несколько рядов кнопок делайте каждый новый ряд с новой строки, например:

Telegram https://telegram.org | Новости https://telegram.org/blog
FAQ https://telegram.org/faq | Скачать https://telegram.org/apps
''' 
			await state.set_state(ED.keyboard)
			type_key = 'key'
			
	await call.message.edit_text(text, reply_markup=backTypeView(type_key))




@adminRouter.message(ED.keyboard)
async def spamStatetkeyboardFunc(msg: Message, state: FSM, bot: Bot):

	try:
		keysList = msg.text.split('\n')

		formatStatus=True

		for key in keysList:
			logger.info(key)
			keys = key.split('|')
			for btn in keys:
				logger.info(btn)
				if check_format_keys(btn) == False:
					formatStatus = False
				break
			if formatStatus==False:
				break

		if formatStatus==False:
			await state.set_state(ED.keyboard)
			
			
		else:
			await state.update_data(keyboard=msg.text)

			data = await state.get_data()

			await editPostFunc(msg, bot, data)
	except Exception as e:
		logger.error(e)
		await state.set_state(ED.keyboard)


@adminRouter.callback_query(F.data=='delkeymomet', ED.keyboard)
async def delkeymometFunc(call: CallbackQuery, state: FSM, bot: Bot):
	await state.update_data(keyboard=[])

	data = await state.get_data()

	await editPostFunc(call, bot, data)


@adminRouter.callback_query(F.data=='delmediam', ED.media)
async def delkeymoMEDIAmetFunc(call: CallbackQuery, state: FSM, bot: Bot):
	await state.update_data(media=None)

	data = await state.get_data()

	await editPostFunc(call, bot, data)


@adminRouter.message(ED.text)
async def spamStatetextFunc(msg: Message, state: FSM, bot: Bot):

	await state.update_data(text=msg.html_text)

	data = await state.get_data()

	await editPostFunc(msg, bot, data)


@adminRouter.message(ED.media)
async def spamStateMediatFunc(msg: Message, bot: Bot, state: FSM, album: List[Message] = None):

	logger.info('media')

	if album is None:
		# text = msg.html_text

		mediaInfo = await getMediaInfo(msg, bot)

		await state.set_state(ED.media)
		await state.update_data(media=f'{mediaInfo["type_"]}|{mediaInfo["file_id"]}')

		# await state.set_state(ED.text)
		# await state.update_data(text=text)

		type_key = mediaInfo['type_key']

	else:

		mediaList = ''

		for m in album:
			mediaInfo = await getMediaInfo(m, bot)

			if m == album[-1]:
				mediaList += f'{mediaInfo["type_"]}|{mediaInfo["file_id"]}'

			else:
				mediaList += f'{mediaInfo["type_"]}|{mediaInfo["file_id"]}/n'

		type_key = 'pv'

		await state.set_state(ED.media)
		await state.update_data(media=mediaList)

	data = await state.get_data()

	await editPostFunc(msg, bot, data)   


@adminRouter.callback_query(F.data=='finisheditpost')
async def finisheditpostFUnc(call: CallbackQuery, state: FSM, bot: Bot):

	user_data = await state.get_data()
	keybaords: list = user_data['keyboard']
	text = user_data['text']
	media = user_data['media']
	id_ = user_data['step_']

	if text == '' or text == None:
		text = 'None'

	async with BotDB() as db:
		await db.updatePostText(int(id_), text, media, str(keybaords))

	await call.message.edit_text('Пост успешно сохранен')
	# await call.message.answer('Добро пожаловать в панель администратора!', reply_markup=mainKeyInline)


@adminRouter.callback_query(F.data=='nextstepspam')
async def spamSettingsFunc(call: CallbackQuery, state: FSM, bot: Bot):

	data = await state.get_data()

	await viewPostFunc(call.from_user.id, call.from_user.first_name, bot, data['text'], data['media'], data['keyboard'])

	text = f'''
Выберите опции для рассылки
'''
	
	await call.message.answer(text, reply_markup=spamSettings)


@adminRouter.callback_query(F.data.startswith('pub_'))
async def pub_Func(call: CallbackQuery, state: FSM, bot: Bot):

	pub_type = call.data.split('_')[1]

	data = await state.get_data()

	match pub_type:
		case 'moment':
			await call.message.answer('Вы хотите опубликовать пост сейчас?', reply_markup=momentSucKey)

		case 'auto':
			text = 'Выберите интервал:'
			await state.set_state(ED.type_time)
			await call.message.answer(text, reply_markup=TimeKey)




@adminRouter.callback_query(F.data=='sucbupmoment')
async def sufoguheruoFun(call: CallbackQuery, state: FSM, bot: Bot):
	async with BotDB() as db:
		users = await db.getUsers()

	data = await state.get_data()

	await call.message.edit_text('Рассылка запущена, ожидайте окончания рассылки')

	live = 0
	dead = 0

	for user in users:
		try:
		
			await viewPostFunc(user['user_id'], user['name'], bot, data['text'], data['media'], data['keyboard'])

			live += 1

			# async with BotDB() as db:
			# 	await db.updateBlock(user['user_id'], 0, bot.id)

		except Exception as e:
			logger.error(e)
			# await call.message.answer(str(e))
			if 'flood' in str(e).lower():
				import asyncio
				await asyncio.sleep(60)
			else:
				# async with BotDB() as db:
				# 	await db.updateBlock(user['user_id'], 1, bot.id)
				dead += 1
	text = f'''
📬 Рассылка заверешена

<i>Успешных:</i> {live} шт
<i>Не удалось отправить:</i> {dead} шт
'''

	await call.message.answer(text)
	# await call.message.answer('Добро пожаловать в панель администратора!', reply_markup=mainKeyInline)




@adminRouter.callback_query(F.data.startswith('timeoutkey_'), ED.type_time)
async def spamStatetype_timeFunc(call: CallbackQuery, state: FSM, bot: Bot):

	type_time = call.data.split('_')[1]

	await state.update_data(type_time=type_time)
	await state.set_state(ED.value_time)

	match type_time:
		case 'minute':
			text = f'''
Отправьте боту интервал времени

Формат: <b>11</b> для публикации каждые 11 минут.
'''
		case 'hour':
			text = f'''
Отправьте боту интервал времени

Формат: <b>11</b> для публикации каждые 11 часов.			
'''
		case 'day':
			text = f'''
Отправьте боту интервал времени

Формат: <b>11</b> для публикации каждые 11 дней.
			
'''

	await call.message.edit_text(text, reply_markup=backFunKey('pub_auto'))


@adminRouter.message(ED.value_time)
async def edateValue_timefunc(msg: Message, state: FSM, bot: Bot):

	try:
		int(msg.text)

		await state.update_data(value_time=msg.text)
		await state.set_state(ED.time_start)

		await msg.answer('Введите дату начала рассылки.\n\nФормат: <code>год-месяц-день часы:минуты</code>', reply_markup=backFunKey('pub_auto'))

	except:
		await state.set_state(ED.value_time)
		await msg.answer('Кажется, Вы ввели дату в неверном формате, попробуйте снова', reply_markup=backFunKey('pub_auto'))


def check_date_range(start_date, end_date, check_date):
	start_date = datetime.strptime(start_date, '%Y-%m-%d')
	end_date = datetime.strptime(end_date, '%Y-%m-%d')
	check_date = datetime.strptime(check_date, '%Y-%m-%d')
	
	if start_date <= check_date <= end_date:
		return True
	else:
		return False


def check_date_time_format(input_string):
	pattern = r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$'
	if re.match(pattern, input_string):
		return True
	else:
		return False


@adminRouter.message(ED.time_start)
async def dateStartFunc(msg: Message, state: FSM, bot: Bot):

	try:
		check = check_date_time_format(f"{msg.text}:00")

		if check:
			user_data = await state.get_data()
			keybaords: list = user_data['keyboard']
			text = user_data['text']
			media = user_data['media']
			type_time = user_data['type_time']
			value_time = user_data['value_time']
			
		
			logger.error(keybaords)

			uniq_id = random.randint(0, 999999999999)

			async with BotDB() as db:
				await db.addNewSpamPost(id=uniq_id, text=text, photo=media, key_ = type_time, value_ = value_time, date=f"{msg.text}", keyboard=str(keybaords))
				
			await msg.answer('Пост успешно создан')
			return msg.answer('Хотите создать новый пост или посмотреть контент план?', reply_markup=spamSelectKey)



	except Exception as e:
		logger.error(e)
		await state.set_state(ED.time_start)

		await msg.answer('Кажется, Вы ввели дату в неверном формате, попробуйте снова', reply_markup=backFunKey('pub_auto'))
		

@adminRouter.callback_query(F.data=='contenplan')
async def contenplanFunc(call: CallbackQuery, state: FSM, bot: Bot):

	await state.clear()

	async with BotDB() as db:
		posts = await db.getAllPost()

	logger.info(posts)

	text = f'''
<b>Запланированно:</b> {len(posts)}
'''
	await call.message.edit_text(text, reply_markup=keyPostsList(posts))



@adminRouter.callback_query(F.data.startswith('viep_'))
async def veiwpOSTfunc(call: CallbackQuery, state: FSM, bot: Bot):

	_, uniq_id = call.data.split('_')

	await state.clear()


	async with BotDB() as db:
		post = await db.getPostID(uniq_id)

	await viewPostFunc(call.from_user.id, call.from_user.first_name, bot, post['text_spam'], post['photo'], post['keyboards'], )

	time_ = f"{post['value_']}{str(post['key_'][0])}"

	text = f'''
Автоповтор: <b>{time_}</b>
Дата отправки следущего поста: {post['date_create']}
'''
	await call.message.answer(text, reply_markup=viewPostKeyID(uniq_id))


@adminRouter.callback_query(F.data.startswith('delp_'))
async def delp_Func(call: CallbackQuery, state: FSM, bot: Bot):

	_, uniq_id = call.data.split('_')

	async with BotDB() as db:
		await db.deleteSpam(uniq_id)
		posts = await db.getAllPost()

	await call.message.edit_text('Пост был удален')

	logger.info(posts)

	# await call.message.answer('Добро пожаловать в панель администратора!', reply_markup=mainKeyInline)
	# await call.message.anser(text, reply_markup=keyPostsList(posts))

