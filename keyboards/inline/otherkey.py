from aiogram.types import *
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import *
from aiogram import Bot, Dispatcher, F, Router
from aiogram.types.web_app_info import WebAppInfo
import re


def find_link(text):
	'''Поиск ссылки в тексте'''
	link = re.search(r'http[s]?:\/\/(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', text)
	if link:
		return link.group()
	return None

def postKey(keyboards: str = None) -> InlineKeyboardMarkup:
    if keyboards is None or keyboards == 'None':
        return None
    
    else:
        keyboardsList = keyboards.split('\n')

        buttons = []

        for keys in keyboardsList:
            timeListKey = []
            btnList = keys.split('|')

            for btn in btnList:
                linkInBtn = find_link(btn)
                if linkInBtn == None:
                    pass
                else:
                    timeListKey.append(InlineKeyboardButton(text=str(btn).replace(linkInBtn, ''), url=linkInBtn))

            buttons.append(timeListKey)
            
        keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
        return keyboard
