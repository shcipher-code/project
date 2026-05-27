from aiogram.types import *
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import *
from aiogram import Bot, Dispatcher, F, Router
from aiogram.types.web_app_info import WebAppInfo
from typing import *
import re
from utils.misc_func.bot_models import Users
import json
import random
import string
from loguru import logger


searchUserKey = InlineKeyboardBuilder()
searchUserKey.row(InlineKeyboardButton(text='🔎 Поиск', switch_inline_query_current_chat='user '))
searchUserKey = searchUserKey.as_markup()


def swithcWorkModeAdminKey(user_id, status):
	key = InlineKeyboardBuilder()

	if status == True:
		text = '🔴 Выключить'
		status = '0'
	else:
		text = '✅ Включить'
		status = '1'


	key.row(InlineKeyboardButton(text=str(text), callback_data=f'aworkmode_{status}_{user_id}'))
	key.row(InlineKeyboardButton(text='⬅️ Назад', callback_data=f'openuser_{user_id}'))

	return key.as_markup()

def setCoinUserKey(user_id: int):
	key = InlineKeyboardBuilder()

	key.row(InlineKeyboardButton(text='🪙 LTC', callback_data=f'coinset_LTC_{user_id}'),
			InlineKeyboardButton(text='🪙 BTC', callback_data=f'coinset_BTC_{user_id}'))
	key.row(InlineKeyboardButton(text='⬅️ Назад', callback_data=f'openuser_{user_id}'))

	return key.as_markup()

def userOptions(role: str, user_id: int):

	key = InlineKeyboardBuilder()

	if role in ['admin', 'owner']:
		key.row(InlineKeyboardButton(text='🔐 Роль', callback_data=f'set_role_{user_id}'),
				InlineKeyboardButton(text='💭 Чат', callback_data=f'set_workchat_user_{user_id}'))
		
		key.row(InlineKeyboardButton(text='💸 Процент', callback_data=f'set_procent_{user_id}'),
				InlineKeyboardButton(text='💳 Реквизиты', callback_data=f'set_requisits_{user_id}'))
		key.row(InlineKeyboardButton(text='📊 Статистика', callback_data=f'statistic_{user_id}'),
				InlineKeyboardButton(text='💱 Валюта', callback_data=f'setcoin_{user_id}'))
		key.row(InlineKeyboardButton(text='💻 Режим работы', callback_data=f'seeworkmode_{user_id}'),)

	if role == 'provider':
		key.row(InlineKeyboardButton(text='💸 Процент', callback_data=f'set_procent_{user_id}'),
				InlineKeyboardButton(text='💳 Реквизиты', callback_data=f'set_requisits_{user_id}'))
		key.row(InlineKeyboardButton(text='📊 Статистика', callback_data=f'statistic_{user_id}'),
				InlineKeyboardButton(text='💱 Валюта', callback_data=f'setcoin_{user_id}'))
		key.row(InlineKeyboardButton(text='💻 Режим работы', callback_data=f'seeworkmode_{user_id}'),)
		
	return key.as_markup()


def setRoleKey(user_id: int):

	key = InlineKeyboardBuilder()

	key.row(InlineKeyboardButton(text='🔐 Администратор', callback_data=f'updrole_{user_id}_admin'),
			InlineKeyboardButton(text='👤 Клиент', callback_data=f'updrole_{user_id}_client'))
	key.row(InlineKeyboardButton(text='💻 Оператор', callback_data=f'updrole_{user_id}_provider'),
			InlineKeyboardButton(text='👻 Юзер', callback_data=f'updrole_{user_id}_user'))
	key.row(InlineKeyboardButton(text='⬅️ Назад', callback_data=f'openuser_{user_id}'))

	return key.as_markup()


#def chatsProviderKey(chats: List[dict]):
def chatsProviderKey(chats: list[dict], start_count: int = 0, step_count: int = 0, allChats: int = 0, call_data: str = 'chat_', params: dict = {}):

	key = InlineKeyboardBuilder()

	logger.info(chats)

	for chat in chats:
		match call_data:
			case 'chat_':
				key.row(InlineKeyboardButton(text=str(chat['chat_name']), callback_data=f'chat_{chat["_id"]}'),
						InlineKeyboardButton(text='🗑 Удалить', callback_data=f'delete_chat_{chat["_id"]}'))
			case 'setchat_':
				key.row(InlineKeyboardButton(text=str(chat['chat_name']), callback_data=f'setchat_{chat["_id"]}_{params["user_id"]}'))
				

	if call_data == 'chat_':
		key.row(InlineKeyboardButton(text=f'➕ Добавить чат', callback_data=f'add_new_chat'))

	key.row(InlineKeyboardButton(text='⬅️ Назад', callback_data=f'list{call_data}back_{start_count}{f"_{params['user_id']}" if call_data=="setchat_" else ""}'),
			
			InlineKeyboardButton(text=f'{step_count}/{allChats}', callback_data=f'kkkk'),
			
			InlineKeyboardButton(text='Вперед ➡️', callback_data=f'list{call_data}next_{step_count}{f"_{params['user_id']}" if call_data=="setchat_" else ""}'),)

	return key.as_markup()


def userProfileInThreadKey():
	key = InlineKeyboardBuilder()
	
	key.row(InlineKeyboardButton(text='🔄 Обновить', callback_data=f'updateinfo_topic'),
			InlineKeyboardButton(text='📊 Статистика', callback_data=f'statistic_topic'))
	
	return key.as_markup()
	


def newPaymentKey(uniq_id):

	key = InlineKeyboardBuilder()

	key.row(InlineKeyboardButton(text='✅ Получено', callback_data=f'accept_payment_{uniq_id}'))
	key.row(InlineKeyboardButton(text='❌ Не получено', callback_data=f'cancel_payment_{uniq_id}'))

	return key.as_markup()


def successPayTwoFactorKey(uniq_id):
	key = InlineKeyboardBuilder()

	key.row(InlineKeyboardButton(text='⬅️ Назад', callback_data=f'backticket_{uniq_id}'),
			InlineKeyboardButton(text='✅ Подтвердить', callback_data=f'saccept_payment_{uniq_id}'))
	
	return key.as_markup()

def cancelPayTwoFactorKey(uniq_id):
	key = InlineKeyboardBuilder()

	key.row(InlineKeyboardButton(text='⬅️ Назад', callback_data=f'backticket_{uniq_id}'),
			InlineKeyboardButton(text='❌ Не получено', callback_data=f'scancel_payment_{uniq_id}'))
	
	return key.as_markup()


def acceptAddKey(chat_id: int):
	key = InlineKeyboardBuilder()

	key.row(InlineKeyboardButton(text='✅ Принять', callback_data=f'accept_chat_{chat_id}'))
	
	return key.as_markup()
	


def withdraftTakeKey(uniq_id: int):
	key = InlineKeyboardBuilder()

	key.row(InlineKeyboardButton(text='♻️ Взять в обработку', callback_data=f'withtake_{uniq_id}'))

	return key.as_markup()


def acceptWorkDayKey(user_id: int):

	key = InlineKeyboardBuilder()

	key.row(InlineKeyboardButton(text='🟢 Принять', callback_data=f'accept_workday_{user_id}'))
	key.row(InlineKeyboardButton(text='🔴 Отказать', callback_data=f'cancel_workday_{user_id}'))

	return key.as_markup()


def autobuySwithcKey(status):
	key = InlineKeyboardBuilder()
	key.row(InlineKeyboardButton(text="🟢 Включить" if int(status) == False else "🔴 Выключить", callback_data=f'autobuy_{"1" if int(status) == False else "0"}'))
	return key.as_markup()



def withdraftKeyFunc(uniq_id: int):
	key = InlineKeyboardBuilder()
	key.button(text='✅ Заверишть вывод', callback_data=f'withdrftcb_suc_{uniq_id}')
	key.button(text='🔴 Отменить', callback_data=f'withdrftcb_fal_{uniq_id}')
	key.button(text='📢 Позвать пользователя', callback_data=f'withdrftcb_get_{uniq_id}')
	key.adjust(1)
	return key.as_markup()


def coinListKeySelect(list_: list, back_: str, adjust: int, sucID: int):

	builder = InlineKeyboardBuilder()

	for item in list_:
		builder.row(InlineKeyboardButton(text=f"{'✅' if item['status'] == 1 else '🔴'} {item['name']}", callback_data=f"{'adp' if item['status'] == 0 else 'delp'}_{sucID}_{item['uniq_id']}"))

	builder.adjust(adjust)

	builder.row(InlineKeyboardButton(text='↩️ Назад', callback_data=back_))
	return builder.as_markup()



def coinListKey(list_: list, call_: str, back_: str, adjust: int):

	builder = InlineKeyboardBuilder()

	for item in list_:
		builder.row(InlineKeyboardButton(text=item['name'], callback_data=f"{call_}_{item['uniq_id']}"))

	builder.adjust(adjust)

	builder.row(InlineKeyboardButton(text='↩️ Назад', callback_data=back_))
	return builder.as_markup()


coinMoveKey = InlineKeyboardBuilder()
coinMoveKey.row(InlineKeyboardButton(text='➕ Добавить', callback_data='add_coin'),
				InlineKeyboardButton(text='📑 Список монет', callback_data='coinslist'))
coinMoveKey.row(InlineKeyboardButton(text='👛 Реквизиты', callback_data='req_list'),
				InlineKeyboardButton(text='💱 Проценты', callback_data='proc_coin'))
coinMoveKey.row(InlineKeyboardButton(text='↩️ Назад', callback_data='backtomovecoins'),
				InlineKeyboardButton(text='🗑 Удалить', callback_data='delete_coin')
				)
coinMoveKey = coinMoveKey.as_markup()


selectTypeCrypto = InlineKeyboardBuilder()
selectTypeCrypto.row(InlineKeyboardButton(text='Монеты', callback_data=f'movecoins'))
selectTypeCrypto.row(InlineKeyboardButton(text='Пары', callback_data=f'opcr_crypto_crypto'))
selectTypeCrypto = selectTypeCrypto.as_markup()

def bakcFunc(call):
	key = InlineKeyboardBuilder()
	key.row(InlineKeyboardButton(text='↩️ Назад', callback_data=call))
	return key.as_markup()

def openDealsListAdmin(dealList: list, start_count: int = 0, step_count: int = 0, allDeals: int = 0, user_id: int = 0):

	key = InlineKeyboardBuilder()

	for deal in dealList:
		key.row(InlineKeyboardButton(text=str(deal['deal_id']), callback_data=f'adod_{deal["deal_id"]}'))
		
	key.row(InlineKeyboardButton(text=f"⬅️ Назад", callback_data=f'ldb_ad_{start_count}'),
			
			InlineKeyboardButton(text=f'{step_count}/{len(allDeals)}', callback_data=f'list_deal_{start_count}'),
			
			InlineKeyboardButton(text="Next ➡️", callback_data=f'ldn_ad_{step_count}'))
	
	key.row(InlineKeyboardButton(text="↩️ User", callback_data=f'openuserad_{user_id}'))
	return key.as_markup()



def adminUserProfileKey(user: Users):
	key = InlineKeyboardBuilder()
	# key.row(InlineKeyboardButton(text='📒 History of operations', callback_data=f'historytrans_{user.user_id}'))
	# key.row(InlineKeyboardButton(text='💼 History deal', callback_data=f'historydeals_{user.user_id}'))
	key.row(InlineKeyboardButton(text=f"{'✅' if user.ban == True else '❌'} Ban", callback_data=f"ban_{user.user_id}_{'0' if user.ban == True else '1'}"),
			InlineKeyboardButton(text=f"{'✅' if user.admin == True else '❌'} Admin", callback_data=f"admin_{user.user_id}_{'0' if user.admin == True else '1'}"),)
	return key.as_markup()


def viewPostKeyID(uniq_id: str):
	key = InlineKeyboardBuilder()
	key.row(InlineKeyboardButton(text='🗑 Удалить', callback_data=f'delp_{uniq_id}'))

	key.row(InlineKeyboardButton(text='↩️ Назад', callback_data=f'contenplan'))
	return key.as_markup()

def clear_html(get_text: str) -> str:
	if get_text is not None:
		get_text = get_text.replace('<code>', '').replace('</code>', '').replace('<b>', '').replace('</b>', '').replace('<i>', '').replace('</i>', '')
	else:
		get_text = ""

	return get_text

def keyPostsList(list_: list):
	key = InlineKeyboardBuilder()
	
	for post in list_:
		print(post)

		print(f"1: {post['photo'] != None}")
		print(f"2: {post['photo'] != 'None'}")
		print(f"3: {post['photo'] != ''}")

		if post['text_spam'] == '':
			media_list = str(post['photo']).split('/n')

			if len(media_list) > 1:
				text = 'Альбом без текста'
			else:
				if media_list[0].split('|')[0] == 'VIDEO_NOTE':
					text = 'Видео кружок' 
				elif media_list[0].split('|')[0] == 'VOICE':
					text = 'Голосовое' 
				else:
					text = 'Альбом'
		else:

			text = str(clear_html(post['text_spam'])) if str(post['text_spam']) != '' else 'Текст'
		key.row(InlineKeyboardButton(text=text, callback_data=f"viep_{post['id']}"))

	key.row(InlineKeyboardButton(text='↩️ Назад', callback_data='backmm'))
	return key.as_markup()

def backFunKey(call):
	key = InlineKeyboardBuilder()
	key.row(InlineKeyboardButton(text='↩️ Назад', callback_data=call))
	return key.as_markup()

TimeKey = InlineKeyboardBuilder()
TimeKey.row(InlineKeyboardButton(text='Минуты', callback_data=f'timeoutkey_minute'),
				  InlineKeyboardButton(text='Часы', callback_data=f'timeoutkey_hour'),
				  InlineKeyboardButton(text='Дни', callback_data=f'timeoutkey_day'))
TimeKey.row(InlineKeyboardButton(text='↩️ Назад', callback_data=f'nextstepspam'))
TimeKey = TimeKey.as_markup()


momentSucKey = InlineKeyboardBuilder()
momentSucKey.row(InlineKeyboardButton(text='Да', callback_data='sucbupmoment'))
momentSucKey.row(InlineKeyboardButton(text='↩️ Назад', callback_data='nextstepspam'))
momentSucKey = momentSucKey.as_markup()

spamSettings = InlineKeyboardBuilder()
spamSettings.row(InlineKeyboardButton(text='Автоповтор', callback_data='pub_auto'))
spamSettings.row(InlineKeyboardButton(text='Моментально', callback_data='pub_moment'))
spamSettings.row(InlineKeyboardButton(text='↩️ Назад', callback_data='viewmpost'))
spamSettings = spamSettings.as_markup()    


spamSelectKey = InlineKeyboardBuilder()
spamSelectKey.row(InlineKeyboardButton(text='Создать пост', callback_data='editpost_5'),
					InlineKeyboardButton(text='Контент план', callback_data='contenplan'))
spamSelectKey = spamSelectKey.as_markup()


def backTypeView(type_, more: bool = None, text: bool = None):
	key = InlineKeyboardBuilder()

	if type_ == 'media':
		if more == False:
			key.row(InlineKeyboardButton(text='🗑 Удалить медиа', callback_data='delmediam'))


	if type_ == 'text':
		key.row(InlineKeyboardButton(text='🗑 Удалить текст', callback_data='deltext'))


	key.row(InlineKeyboardButton(text='↩️ Назад', callback_data='viewmpost'))
	return key.as_markup()


def editPostFuncKey(type_: str, spam: bool = None, keyboard: bool = None, url_btn: bool = None):
	'''
	t - text, 
	pv - photo or video
	vv - voice or video note
	'''
	key = InlineKeyboardBuilder()

	match type_:
		case 't':
			key.row(InlineKeyboardButton(text='Текст', callback_data=f'editp_text'),
					InlineKeyboardButton(text='Медиа', callback_data=f'editp_media'))
					
			if url_btn:
				key.row(InlineKeyboardButton(text='➕ URL-кнопки', callback_data=f'editp_key'),
						InlineKeyboardButton(text='❌ Отмена', callback_data=f'backmm'))
			else:
				key.row(InlineKeyboardButton(text='❌ Отмена', callback_data=f'backmm'))

			if keyboard != False:
				key.row(InlineKeyboardButton(text='🗑 Удалить кнопки', callback_data='delkeymomet'))
			key.row(InlineKeyboardButton(text='💾 Сохранить' if spam == None else 'Продолжить ➡️', callback_data='finisheditpost' if spam == None else 'nextstepspam'))

		case 'pv':
			key.row(InlineKeyboardButton(text='Текст', callback_data=f'editp_text'),
					InlineKeyboardButton(text='Медиа', callback_data=f'editp_media'))
			if url_btn:
				key.row(InlineKeyboardButton(text='➕ URL-кнопки', callback_data=f'editp_key'),
						InlineKeyboardButton(text='❌ Отмена', callback_data=f'backmm'))
			else:
				key.row(InlineKeyboardButton(text='❌ Отмена', callback_data=f'backmm'))
			if keyboard != False:
				key.row(InlineKeyboardButton(text='🗑 Удалить кнопки', callback_data='delkeymomet'))
			key.row(InlineKeyboardButton(text='💾 Сохранить' if spam == None else 'Продолжить ➡️', callback_data='finisheditpost' if spam == None else 'nextstepspam'))

		case 'vv':

			if url_btn:
				key.row(InlineKeyboardButton(text='➕ URL-кнопки', callback_data=f'editp_key'),
						InlineKeyboardButton(text='Медиа', callback_data=f'editp_media'))
			else:
				key.row(InlineKeyboardButton(text='Медиа', callback_data=f'editp_media'))

			if keyboard != False:
				key.row(InlineKeyboardButton(text='🗑 Удалить кнопки', callback_data='delkeymomet'))
			key.row(InlineKeyboardButton(text='❌ Отмена', callback_data=f'backmm'),
					InlineKeyboardButton(text='💾 Сохрнаить' if spam == None else 'Продолжить ➡️', callback_data='finisheditpost' if spam == None else 'nextstepspam'))
	return key.as_markup()




def find_link(text):
	'''Поиск ссылки в тексте'''
	link = re.search(r'http[s]?:\/\/(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', text)
	if link:
		return link.group()
	return None

def postKey(keyboards: str = None) -> InlineKeyboardMarkup:
	if keyboards is None or keyboards == 'None' or keyboards==[] or keyboards == '[]':
		return None
	
	else:
		keyboardsList = keyboards.split('\n')

		buttons = []

		for keys in keyboardsList:
			timeListKey = []
			btnList = keys.split('|')

			for btn in btnList:
				linkInBtn = find_link(btn)
				timeListKey.append(InlineKeyboardButton(text=str(btn).replace(linkInBtn, ''), url=linkInBtn))

			buttons.append(timeListKey)
			
		keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
		return keyboard

def backToeePostKey(id_: int):
	key = InlineKeyboardBuilder()
	key.row(InlineKeyboardButton(text='↩️ Назад', callback_data=f'backmm'))
	
	return key.as_markup()


backToSetting = InlineKeyboardBuilder()
backToSetting.row(InlineKeyboardButton(text='↩️ Назад', callback_data=f'backsettings'))
backToSetting = backToSetting.as_markup()

settingsInlineKey = InlineKeyboardBuilder()


settingsInlineKey.row(InlineKeyboardButton(text='💭 Чат', callback_data='chat_work'))
settingsInlineKey = settingsInlineKey.as_markup()

setChatKey = InlineKeyboardBuilder()
setChatKey.row(InlineKeyboardButton(text='🔑 Задать чат', callback_data='set_chat_work'))
setChatKey = setChatKey.as_markup()

spamKey = InlineKeyboardBuilder()
spamKey.row(InlineKeyboardButton(text='👨🏻‍💻 Создать пост', callback_data='createPostSpam'))
spamKey.row(InlineKeyboardButton(text='📑 Просмотреть посты', callback_data='spamlist'))
spamKey = spamKey.as_markup()

backSpam = InlineKeyboardBuilder()
backSpam.row(InlineKeyboardButton(text='↩️ Назад', callback_data='spamsetting'))
backSpam = backSpam.as_markup()



waitKey = InlineKeyboardBuilder()
waitKey.row(InlineKeyboardButton(text='⏳ Подождите', callback_data=f'wait'))
waitKey = waitKey.as_markup()




backSpam= InlineKeyboardBuilder()
backSpam.row(InlineKeyboardButton(text='↩️ К посту', callback_data=f'back_spam'))
backSpam=backSpam.as_markup()


spamMainKey = InlineKeyboardBuilder()
spamMainKey.row(InlineKeyboardButton(text='🎬 Медиа', callback_data=f'spam_media'),
		InlineKeyboardButton(text='🔗 URL Кнопки', callback_data=f'spam_keyboards'))
spamMainKey.row(InlineKeyboardButton(text='↩️ Назад', callback_data='spamsetting'),
		InlineKeyboardButton(text='📄 Текст', callback_data=f'spam_text'),)
spamMainKey = spamMainKey.as_markup()



adminPanelWeb = InlineKeyboardBuilder()
adminPanelWeb.row(InlineKeyboardButton(text='📱 WebApp', web_app=WebAppInfo(url='https://phcode.space/redir?type=panel')))
adminPanelWeb = adminPanelWeb.as_markup()

def contentKeyFunc(voice: int, photo: int, video: int, document: int, video_note: int, link: int):
	key = InlineKeyboardBuilder()
	key.row(InlineKeyboardButton(text=f"{'✅' if voice == 1 else '🔴'} Голосовые", callback_data=f'cont_voice_{"1" if voice == 0 else "0"}'),
			InlineKeyboardButton(text=f"{'✅' if photo == 1 else '🔴'} Фото", callback_data=f'cont_photo_{"1" if photo == 0 else "0"}'))
	key.row(InlineKeyboardButton(text=f"{'✅' if video == 1 else '🔴'} Видео", callback_data=f'cont_video_{"1" if video == 0 else "0"}'),
			InlineKeyboardButton(text=f"{'✅' if document == 1 else '🔴'} Документы", callback_data=f'cont_document_{"1" if document == 0 else "0"}'))
	key.row(InlineKeyboardButton(text=f"↩️ Назад", callback_data=f'backsettings'),
			InlineKeyboardButton(text=f"{'✅' if video_note == 1 else '🔴'} Кружки", callback_data=f'cont_videonote_{"1" if video_note == 0 else "0"}'))
	return key.as_markup()



def settingsKey(work: int, sleep: int, captcha: int):
	key = InlineKeyboardBuilder()
	key.row(InlineKeyboardButton(text=f"{'✅' if work == 1 else '🔴'} Тех.работы", callback_data=f'workbot_{"1" if work == 0 else "0"}'),
			InlineKeyboardButton(text=f"{'✅' if captcha == 1 else '🔴'} Капча", callback_data=f'capthca_{"1" if captcha == 0 else "0"}'))
	key.row(InlineKeyboardButton(text=f"{'✅' if sleep == 1 else '🔴'} Работа", callback_data=f'sleepbot_{"1" if sleep == 0 else "0"}'),
			InlineKeyboardButton(text='📷 Контент', callback_data=f'succontent'))
	return key.as_markup()


def userMute(user_id, status: str):
	key = InlineKeyboardBuilder()
	key.row(InlineKeyboardButton(text=f"{'✅' if status == 1 else '🔴'} Бан", callback_data=f'usban_{user_id}_{"1" if status == 0 else "0"}'))
	return key.as_markup()


def backContent(type_, type_content: str = None):
	key= InlineKeyboardBuilder()
	if type_content == 'media':
		key.row(InlineKeyboardButton(text='🗑 Удалить медиа', callback_data=f'{type_}_delete_media'))
	elif type_content == 'key':
		key.row(InlineKeyboardButton(text='🗑 Удалить кнопки', callback_data=f'{type_}_delete_key'))
	else:
		pass

	key.row(InlineKeyboardButton(text='↩️ К посту', callback_data=f'{type_}_edit'))
	key=key.as_markup()
	return key

def contentMainKey(type_):
	key = InlineKeyboardBuilder()
	key.row(InlineKeyboardButton(text='🎬 Медиа', callback_data=f'post_media_{type_}'),
			InlineKeyboardButton(text='🔗 URL Кнопки', callback_data=f'post_keyboards_{type_}'))
	key.row(InlineKeyboardButton(text='📄 Текст', callback_data=f'post_text_{type_}'),)
	if type_ == 'spam':
		key.row(InlineKeyboardButton(text='▶️ Начать рассылку', callback_data=f'startspam'),)

	key = key.as_markup()
	return key


def withdraftAdminKey(uniq_id: int):
	key = InlineKeyboardBuilder()
	key.row(InlineKeyboardButton(text='📤 Successfully withdrawn', callback_data=f'sucwith_{uniq_id}'))
	key.row(InlineKeyboardButton(text='⚠️ Cancel withdrawal', callback_data=f'canwith_{uniq_id}'))
	return key.as_markup()


def dealSearchKey(deal_id, arb, linkchat = False):
	key = InlineKeyboardBuilder()
	if arb:
		key.row(InlineKeyboardButton(text='To the buyer', callback_data=f'arb_b_{deal_id}'))
		key.row(InlineKeyboardButton(text='To the seller', callback_data=f'arb_s_{deal_id}'))
		key.row(InlineKeyboardButton(text='🔗 Link to the chat', url=linkchat))

	return key.as_markup()


def adminTwoarbitrageResult(deal_id: int, type_: str):
	key = InlineKeyboardBuilder()
	key.row(InlineKeyboardButton(text='Yes', callback_data=f'sarb_{type_}_{deal_id}'))
	key.row(InlineKeyboardButton(text='No, back', callback_data=f'odad_{deal_id}'))
	return key.as_markup()


def arbitrageResult(deal_id: int):
	key = InlineKeyboardBuilder()
	key.row(InlineKeyboardButton(text='To the buyer', callback_data=f'arb_b_{deal_id}'))
	key.row(InlineKeyboardButton(text='To the seller', callback_data=f'arb_s_{deal_id}'))
	return key.as_markup()

def twoarbitrageResult(deal_id: int, type_: str):
	key = InlineKeyboardBuilder()
	key.row(InlineKeyboardButton(text='Yes', callback_data=f'sarb_{type_}_{deal_id}'))
	key.row(InlineKeyboardButton(text='No, back', callback_data=f'opdc_{deal_id}'))
	return key.as_markup()


def addBotInChat(link: str):
	key = InlineKeyboardBuilder()
	key.row(InlineKeyboardButton(text='↗️ Добавить бота в чат', url=link))
	key.row(InlineKeyboardButton(text='↩️ Назад', callback_data='all_chats'))    
	return key.as_markup()        


def addChatKey(chat_id: int):
	key = InlineKeyboardBuilder()
	key.row(InlineKeyboardButton(text='✅ Задать', callback_data=f'addchat_{chat_id}'))
	key.row(InlineKeyboardButton(text='↩️ Назад', callback_data='set_chat_work'))
	return key.as_markup()


backChat = InlineKeyboardBuilder()
backChat.row(InlineKeyboardButton(text='↩️ Назад', callback_data='chat_work'))
backChat = backChat.as_markup()


userAdminKey = InlineKeyboardBuilder()
userAdminKey.row(InlineKeyboardButton(text='🔎 Поиск', switch_inline_query_current_chat='user '))
userAdminKey = userAdminKey.as_markup()

def userOpenKey(user_id: int, admin: int, moder: int, ban: int):
	key = InlineKeyboardBuilder()

	key.row(InlineKeyboardButton(text=f'{"✅" if admin == 1 else "❌"} Админ', callback_data=f'usadmin_{user_id}_{"0" if admin == 1 else "1"}'),
			InlineKeyboardButton(text=f'{"✅" if moder == 1 else "❌"} Модератор', callback_data=f'usmoder_{user_id}_{"0" if moder == 1 else "1"}'),
			InlineKeyboardButton(text=f'{"✅" if ban == 1 else "❌"} Бан', callback_data=f'usban_{user_id}_{"0" if ban == 1 else "1"}'))

	return key.as_markup()


def backUserProfileAdmin(user_id: int):
	key = InlineKeyboardBuilder()
	key.row(InlineKeyboardButton(text='↩️ Назад', callback_data=f'useropen_{user_id}'))
	return key.as_markup()



def viewerExcKey(cityList: list[dict], start_count: int = 0, step_count: int = 0, allCity: int = 0) -> InlineKeyboardMarkup:
	key = InlineKeyboardBuilder()
	
	for city in cityList:

		loadPair = json.loads(city['pair_json'])
		city['pair_json'] = loadPair

		name = str(f'🆔 {city["uniq_id"]} | {city["pair_json"]["name_pair"]}')

		key.row(InlineKeyboardButton(text=name, callback_data=f'opentc_tx_{city["uniq_id"]}'))

		
	key.row(InlineKeyboardButton(text='⬅️ Назад', callback_data=f'listtc_tx_back_{start_count}'),
			
			InlineKeyboardButton(text=f'{step_count}/{len(allCity)}', callback_data=f'kkkk'),
			
			InlineKeyboardButton(text='Вперед ➡️', callback_data=f'listtc_tx_next_{step_count}'),)
	
	return key.as_markup()


def openTicketAdmin(uniq_id): 
	key = InlineKeyboardBuilder()

	key.row(InlineKeyboardButton(text='👁 Открыть заявку', callback_data=f'opentc_tx_{uniq_id}'))

	return key.as_markup()

	