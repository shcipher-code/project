from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import *
from typing import Any, Dict, Union
from loader import *
from aiogram.filters.chat_member_updated import ChatMemberUpdatedFilter, IS_NOT_MEMBER, MEMBER, ADMINISTRATOR
from datetime import datetime
from keyboards.reply.usermainkey import *
from keyboards.inline.userinlinekey import *
from loguru import logger
from utils.misc_func.bot_models import *

from utils.misc_func.messagefunc import *
from typing import *
from keyboards.inline.adminkeyinline import *
from random import randint
from states.other_state import *


@captchaRouter.message()
async def IsNotCaptchaFunc(msg: Message, state: FSM):

    await state.clear()

    captcha = generate_capthcat()

    
    image_from_pc = FSInputFile(f'data/emoji_photo/{captcha["photo"]}', filename='capthca.jpg')#"C:\\Users\\Administrator\\Desktop\\supportbot\\5872.png")

    suc_emoji = captcha["photo"].replace('.jpg', '')

    logger.info(suc_emoji)
    logger.info(image_from_pc)

    await state.set_state(capthcaState.uniq)
    await state.update_data(uniq=suc_emoji)
    await state.set_state(capthcaState.reply)

    await msg.answer_photo(image_from_pc, 'Выберите смайлик с фотографии', reply_markup=capthcaKeyUser())



@captchaRouter.callback_query(capthcaState.reply, F.data.startswith('capt_'))
async def capthcaStatereplyFuncccc(call: CallbackQuery, state: FSM):

    data = await state.get_data()

    if call.data.split('_')[1] == str(data['uniq']):
        async with BotDB() as db:
            await db.updateCaptcha(call.from_user.id, True)

        await state.clear()

        await call.message.delete()

        await bot.send_message(call.from_user.id, '✅ Капча пройдена успешно, Вы можете дальше пользоваться ботом, для этого воспользуйтесь кнопкой ниже 👇', reply_markup=mainMenuReplyKey)

        #await call.message.answer('✅ Капча пройдена успешно, Вы можете дальше пользоваться ботом, для этого воспользуйтесь кнопкой ниже 👇', reply_markup=mainMenuReplyKeys)
    
    else:

        captcha = generate_capthcat()

        image_from_pc = FSInputFile(f'data/emoji_photo/{captcha["photo"]}', filename='capthca.jpg')#"C:\\Users\\Administrator\\Desktop\\supportbot\\5872.png")

        suc_emoji = captcha["photo"].replace('.jpg', '')

        await state.set_state(capthcaState.uniq)
        await state.update_data(uniq=suc_emoji)
        await state.set_state(capthcaState.reply)

        await call.message.delete()

        await call.message.answer_photo(image_from_pc, '❗️ Капча пройдена не верно, попробуйте еще', reply_markup=capthcaKeyUser())





# @userRouter.message(NotSuccessContentType())
# async def NotSuccessContentTypeFunc(msg: Message, state: FSM):
#     await state.clear()

#     text = f'''
# 🔴 Данный контент запрещен для отправки
# '''
#     await msg.answer(text)


@userRouter.message(IsTechWork())
async def IsTechWorkFunc(msg: Message, state: FSM):

    await state.clear()

    text = f'''
🔧 Ведутся технические работы
'''

    await msg.answer(text)







