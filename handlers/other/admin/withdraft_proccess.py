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


@adminRouter.callback_query(F.data.startswith('withdrftcb_'))
async def withdrftcbFunc(call: CallbackQuery, state: FSM):

    _, type_, uniq_id = call.data.split('_')

    async with BotDB() as db:
            withdraftInfo = await db.getWithdraftID(int(uniq_id))
            user = await db.getUser(int(withdraftInfo['user_id']))

    match type_:

        case 'suc':
            async with BotDB() as db:
                await db.withdraftProccess(uniq_id, 'suc', call.from_user.id, call.from_user.first_name)

            text = f'''
🔔 <b>{user["name"]}</b>, ваша заявка на вывод <code>{withdraftInfo['amount']}р</code> была <b>успешно</b> обработана оператором, средства были отправлены на ваши реквизиты 🎉

<b>ID заявки:</b> <code>{withdraftInfo["uniq_id"]}</code>

<b>Если у Вас остались вопросы Вы смело можете их задать в нашем <a href="https://t.me/DexObmenHelp_bot">боте поддержки</a>, он находится</b> "<i>💻 Поддержка >>> 📞 Тех поддержка</i>"
'''
            admin_text = f'''

🔔 Заявку обработал <code>{call.from_user.first_name}</code>'''
            key = None
            

        case 'fal':
            async with BotDB() as db:
                await db.withdraftProccess(uniq_id, 'fal', call.from_user.id, call.from_user.first_name)

            text = f'''
🔔 <b>{user["name"]}</b>, ваша заявка на вывод <code>{withdraftInfo['amount']}р</code> была <b>отклонена</b> оператором ⚠️
💸 <b>Средства были возвращены на ваш баланс</b>

<b>ID заявки:</b> <code>{withdraftInfo["uniq_id"]}</code>

<b>Если у Вас остались вопросы Вы смело можете их задать в нашем <a href="https://t.me/DexObmenHelp_bot">боте поддержки</a>, он находится</b> "<i>💻 Поддержка >>> 📞 Тех поддержка</i>"
'''
            
            admin_text = f'''

🔔 Заявку обработал <code>{call.from_user.first_name}</code>'''
            key = None
            
        case 'get':
            text = f'''
🔔 <b>{user["name"]}</b>, есть проблемы с вашей заявки на вывод <code>{withdraftInfo['amount']}р</code> ⚠️

📞 Обратитесь в <a href="https://t.me/DexObmenHelp_bot">техническую поддержку 👈🏻</a> с текстом <code>Проблема с заявкой на вывод средств. ID заявки: <code>{withdraftInfo["uniq_id"]}</code></code>

<b>ID заявки:</b> <code>{withdraftInfo["uniq_id"]}</code>

<b>Наш бот поддержки находится в разделе</b> "<i>💻 Поддержка >>> 📞 Тех поддержка</i>"
'''
            admin_text = f'''
🔔 Пользователю было отправлено уведомление об обращении в тех поддержку'''
            
            key = withdraftKeyFunc(withdraftInfo['uniq_id'])

    try:
        await bot.send_message(user['user_id'], text)

        adminMessage = call.message.html_text + admin_text
    
        await call.message.edit_text(adminMessage, reply_markup=key)


    except Exception as e:
        logger.error(e)
        
        await call.answer('Не получилось обраотать заявку. Кажется, пользователь заблокировал бота')