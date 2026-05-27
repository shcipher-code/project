# - *- coding: utf- 8 - *-
from aiogram.filters import BaseFilter
from aiogram.types import Message, CallbackQuery

from data.config import ADMIN, db
from aiogram import Bot, Dispatcher, F, Router
from loguru import logger
from utils.misc_func.bot_models import *
from typing import *

from utils.misc_func.otherfunc import get_date



# Проверка на админа
class IsAdmin(BaseFilter):
    async def __call__(self, message: Union[Message, CallbackQuery]) -> bool:
       
        try:
            user = await db.get_user_info(message.from_user.id)

        except:
            user = None

        if user is None:
            return True

        if message.from_user.id in ADMIN or user['role'] in ['admin', 'owner']:
            return True
        else:
            return False
        

class IsClient(BaseFilter):
    async def __call__(self, message: Union[Message, CallbackQuery]) -> bool:
       
        user = await db.get_user_info(message.from_user.id)

        if user is None:
            return False

        if user['role'] == 'client':
            return True
        else:
            return False
        
class IsProvider(BaseFilter):
    async def __call__(self, message: Union[Message, CallbackQuery]) -> bool:
       
        user = await db.get_user_info(message.from_user.id)

        if user is None:
            return False

        if user['role'] == 'provider':
            return True
        else:
            return False


class workChatProvider(BaseFilter):
    async def __call__(self, message: Union[Message, CallbackQuery]) -> bool:
        user = await db.get_user_info(message.from_user.id)

        try:
            chatd_id = message.chat.id

        except:
            chatd_id = message.message.chat.id

        if user['connect_chat_id'] == chatd_id:
            return True
        else:
            return False

class workChatClient(BaseFilter):
    async def __call__(self, message: Union[Message, CallbackQuery]) -> bool:
        user = await db.get_user_info(message.from_user.id)

        try:
            chatd_id = message.chat.id
            command = message.text

        except:
            chatd_id = message.message.chat.id
            command = None

        if user['chat_id'] == chatd_id or command=='/auth_user':
            return True
        else:
            return False
        

class isProvider(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        user = await db.get_user_info(message.from_user.id)

        if user['role'] in ['admin', 'provider', 'owner']:
            return True
        else:
            return False
        

class isClient(BaseFilter):

    async def __call__(self, message: Message) -> bool:
        user = await db.get_user_info(message.from_user.id)

        if user['role'] in ['client', 'owner', 'admin']:
            return True
        else:
            return False



# Проверка на админа
class IsNotAdmin(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        if message.from_user.id in ADMIN:
            return False
        else:
            return True
        


        



class IsWork(BaseFilter):
    async def __call__(self, message: Message) -> bool:

        
        settings = await db.get_settings()
        user = await db.get_user_info(message.from_user.id)

        if message.from_user in ADMIN:
            logger.info(True)

            return True

        if settings['workbot'] == 1 and settings['technical_work'] == 0 and user['captcha'] == 1:
            logger.info(True)
            return True
        else:
            logger.info(False)

            return False
        



class IsTechWork(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        
        settings = await db.get_settings()
        user = await db.get_user_info(message.from_user.id)

        if settings['technical_work'] == False or message.from_user.id in ADMIN or user['role'] in ['admin', 'owner']:
            return False
        
        else:
            return True


class IsChat(BaseFilter):
    async def __call__(self, message: Union[Message, CallbackQuery]) -> bool:

        try:
            type_ = message.chat.type

        except:
            type_ = message.message.chat.type

        logger.info(type_)

        if str(type_) != 'private':
            return True
        else:
            return False



class IsPrivate(BaseFilter):
    async def __call__(self, message: Union[Message, CallbackQuery]) -> bool:
        
        try:
            if message.chat.type == 'private':
                return True
            else:
                return False
            
        except:

            if message.message.chat.type == 'private':
                return True
            else:
                return False
      

class IsBan(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        
        user = await db.get_user_info(message.from_user.id)

        if user is None:
            return True

        return user['ban']

