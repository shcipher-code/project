from aiogram.types import *


def mainKeyReply():
	
	kb = [
			[
				KeyboardButton(text='Главная', icon_custom_emoji_id='5398084115029323773'),
				KeyboardButton(text='Подписки', icon_custom_emoji_id='5400066530199236104')
			],
			[
				KeyboardButton(text='Финансы', icon_custom_emoji_id='5400244917370909491'),
				KeyboardButton(text='Друзьям', icon_custom_emoji_id='5400319018441663703')
			],
			# [
			# 	KeyboardButton(text='Поддержка', icon_custom_emoji_id='5260535596941582167'),
			# 	KeyboardButton(text='Инструкции', icon_custom_emoji_id='5258328383183396223')
			# ],
		]
	menuReply = ReplyKeyboardMarkup(
		keyboard=kb,
		resize_keyboard=True
	)

	return menuReply