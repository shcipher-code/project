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
from keyboards.inline.exchangekey import *
import re, json


async def ticketDefaultTextSell(uniq_id) -> str:

    async with BotDB() as db:
        exchangeData = await db.getExchangeProccess(uniq_id)
        user = await db.getUser(exchangeData['user_id'])
        waitPayments = await db.userNotFinishExchanges(exchangeData['user_id'])

    loadPair = json.loads(exchangeData['pair_json'])
    reqGet = json.loads(exchangeData['requisits_get'])

    exchangeData['pair_json'] = loadPair
    exchangeData['requisits_get'] = reqGet

    logger.warning(exchangeData['tx_id'])
    logger.warning('ДО СЮДАВА ДОШЕЛ')

    profitAdmin = float(exchangeData["crypto_amount"]) * float(exchangeData["pair_json"]['course'])

    if exchangeData["pair_json"]["crypto_full_name"].lower() == 'ltc' and exchangeData['tx_id'] != None:
        tx_link = f'https://blockchair.com/ru/litecoin/transaction/{exchangeData["tx_id"]}'

    elif exchangeData["pair_json"]["crypto_full_name"].lower() == 'btc' and exchangeData['tx_id'] != None:
        tx_link = f'https://www.blockchain.com/explorer/transactions/btc/{exchangeData["tx_id"]}'

    else:
        tx_link = ''
    logger.warning('ДО СЮДАВА ДОШЕЛ')

    first_text = tx_link if exchangeData.get('method_pay') != 'not_full_paid' else '‼️ <b>Внимание, это заявка с перерасчетом суммы, смотрите поступление средств</b> ‼️'
    logger.warning('ДО СЮДАВА ДОШЕЛ')

    text = f'''
<b>🟠 Покупаем крипту 🟠</b>
    
🆔 Заявки: <code>{exchangeData["uniq_id"]}</code>
🔁 Направление: <code>{exchangeData["pair_json"]["name_pair"]}</code>
💰 К отправке: <code>{exchangeData["clear_amount"]}</code>
👛 Реквизиты отправки: {exchangeData["address_send"]}

🔁 Всего обменов: <code>{user["exchanges"]}</code>
✅ Завершенных: <code>{user["exchanges_success"]}</code>
⏳ В ожидании: <code>{len(waitPayments)}</code>
❌ Отмененных: <code>{user["exchanges_false"]}</code>

💸 Получено <code>{exchangeData["crypto_amount"]} {exchangeData["pair_json"]["crypto_full_name"]}</code>
💲 Реальная стоимость: <code>{round(profitAdmin, 2)}</code>
♻️ Чистая прибыль: <code>{round(profitAdmin - float(exchangeData["clear_amount"]), 2)}</code>
💱 Курс на момент обмена: <code>{round(float(exchangeData["pair_json"]['course']), 2)}</code>

📥 Реквизиты получения: <code>{exchangeData["requisits_get"]["response"]["payments"][0]["payment_address"]}</code>
{first_text}
'''
    
    return text



@adminRouter.callback_query(F.data.startswith('takseexc_'))
async def takeesxc_Func(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]

    logger.warning('ПРОБУЮ ВЗЯТЬ')

    async with BotDB() as db:
        exchangeData = await db.getExchangeProccess(uniq_id)
        if exchangeData['support_id'] != None:
            logger.warning('ПРОБУЮ ВЗЯТЬ')

            return call.answer('Эту заявку обрабатывает другой оператор', True)
        await db.updateExchangeSupport(call.from_user.first_name, call.from_user.id, uniq_id)
        await db.updateExhcangeStatus(uniq_id, 'wait_send_fiat')

    loadPair = json.loads(exchangeData['pair_json'])
    reqGet = json.loads(exchangeData['requisits_get'])

    exchangeData['pair_json'] = loadPair
    exchangeData['requisits_get'] = reqGet
        
    logger.warning('ПРОБУЮ ВЗЯТЬ')

    logger.info(exchangeData)

    text = call.message.html_text + f'\n🔹 Обрабатывает: <code>{call.from_user.first_name} ({call.from_user.id})</code>'

    key = preProcessExcSellKey(uniq_id, exchangeData["requisits_get"]["response"]["payments"][0]["payment_address"])

    return call.message.edit_text(text, reply_markup = key)



@adminRouter.callback_query(F.data.startswith('presendfiat_'))
async def presendfiat_Func(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        exchangeData = await db.getExchangeProccess(uniq_id)

    if exchangeData['support_id'] != call.from_user.id:
        return call.answer('Эту заявку обрабатывает другой оператор', True)
    
    await call.answer('Вы уверены что хотите закончить обработку?')

    return call.message.edit_reply_markup(reply_markup=sendFiatKey(uniq_id))


@adminRouter.callback_query(F.data.startswith('sendfiat_'))
async def sendfiat__Func(call: CallbackQuery,  state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        await db.updateExhcangeStatus(uniq_id, 'success')
        exchangeData: dict = await db.getExchangeProccess(uniq_id)

    if exchangeData['support_id'] != call.from_user.id:
        return call.answer('Эту заявку обрабатывает другой оператор', True)


    user_id = exchangeData.get('user_id')

    async with BotDB() as db:
        await db.updateExchangesUser(user_id, 'success')

    loadPair = json.loads(exchangeData['pair_json'])
    reqGet = json.loads(exchangeData['requisits_get'])

    exchangeData['pair_json'] = loadPair
    exchangeData['requisits_get'] = reqGet

    logger.info(exchangeData)

    async with BotDB() as db:
        settings:dict = await db.getSettings()

    logger.info(settings)

    amount_fiat = exchangeData['fiat_amount']
    logger.info(amount_fiat)

    if amount_fiat < 3000:
        cashback_procent = settings.get('one_lvl')

    elif amount_fiat >= 3000 and amount_fiat < 5000:
        cashback_procent = settings.get('two_lvl')

    elif amount_fiat >= 5000 and amount_fiat < 10000:
        cashback_procent = settings.get('three_lvl')

    elif amount_fiat >= 10000:
        cashback_procent = settings.get('four_lvl')

    else:
        cashback_procent = 0

    reff = round((amount_fiat * (cashback_procent / 100)), 2)

    text_user = f'''
✅ Ваша заявка на обмен <code>{exchangeData["pair_json"]["name_pair"]}</code> была успешно обработана

⏳ Ожидайте поступление средств на ваши реквизиты: <code>{exchangeData["address_send"]}</code>

🆔 Заявки: <code>{exchangeData["uniq_id"]}</code>

💸 Начислено кэшбека: <code>{reff}</code>

📞 Если у Вас есть вопросы Вы можете обратиться в <a href="https://t.me/DexObmenHelp_bot">техническую поддержку 👈🏻</a>
'''
    
    await bot.send_message(exchangeData['user_id'], text_user)

    message_admin = call.message.html_text + '\n\n🟩 Заявка успешно обработана'

    return call.message.edit_text(message_admin, reply_markup=postViewExchangeSell(uniq_id))


@adminRouter.callback_query(F.data.startswith('prefalsefiat_'))
async def prefalsefiat_Func(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        exchangeData = await db.getExchangeProccess(uniq_id)

    if exchangeData['support_id'] != call.from_user.id:
        return call.answer('Эту заявку обрабатывает другой оператор', True)
    
    await call.answer('Вы уверены что хотите отменить заявку?')

    return call.message.edit_reply_markup(reply_markup=cancelFiatKey(uniq_id))



@adminRouter.callback_query(F.data.startswith('falsefiat_'))
async def falsesend_Func(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        await db.updateExhcangeStatus(uniq_id, 'cancel_admin')
        exchangeData: dict = await db.getExchangeProccess(uniq_id)
        

    if exchangeData['support_id'] != call.from_user.id:
        return call.answer('Эту заявку обрабатывает другой оператор', True)

    user_id = exchangeData.get('user_id')

    async with BotDB() as db:
        await db.updateExchangesUser(user_id, 'false')

    loadPair = json.loads(exchangeData['pair_json'])
    reqGet = json.loads(exchangeData['requisits_get'])

 
    exchangeData['pair_json'] = loadPair
    exchangeData['requisits_get'] = reqGet

    logger.info(exchangeData)

    text_user = f'''
🔻 Ваша заявка на обмен <code>{exchangeData["pair_json"]["name_pair"]}</code> была отклонена администраторами

🆔 Заявки: <code>{exchangeData["uniq_id"]}</code>
📞 Если у Вас есть вопросы Вы можете обратиться в <a href="https://t.me/DexObmenHelp_bot">техническую поддержку 👈🏻</a>
'''
    
    await bot.send_message(exchangeData['user_id'], text_user)

    message_admin = call.message.html_text + '\n\n🟥 Заявка отменена'

    return call.message.edit_text(message_admin, reply_markup=postViewExchangeSell(uniq_id))


@adminRouter.callback_query(F.data.startswith('prepassexcs_'))
async def prepassexcs_Func(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        
        exchangeData = await db.getExchangeProccess(uniq_id)

    if exchangeData['support_id'] != call.from_user.id:
        return call.answer('Эту заявку обрабатывает другой оператор', True)
    
    await call.answer('Вы уверены что хотите передать заявку?')

    return call.message.edit_reply_markup(reply_markup=passExcKeySell(uniq_id))



@adminRouter.callback_query(F.data.startswith('passexcs_'))
async def passexcs_Func(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        exchangeData = await db.getExchangeProccess(uniq_id)

    if exchangeData['support_id'] != call.from_user.id:
        return call.answer('Эту заявку обрабатывает другой оператор', True)

    async with BotDB() as db:
        await db.updateExchangeSupport(None, None, uniq_id)
        await db.updateExhcangeStatus(uniq_id, 'wait_fiat')
    
    text = await ticketDefaultTextSell(uniq_id)

    return call.message.edit_text(text, reply_markup=takeSellKey(uniq_id))




@adminRouter.callback_query(F.data.startswith('notifusertickets_'))
async def notifuserticketFunc(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        exchangeData = await db.getExchangeProccess(uniq_id)

    loadPair = json.loads(exchangeData['pair_json'])
    reqGet = json.loads(exchangeData['requisits_get'])

    exchangeData['pair_json'] = loadPair
    exchangeData['requisits_get'] = reqGet

    if exchangeData['support_id'] != call.from_user.id:
        return call.answer('Эту заявку обрабатывает другой оператор', True)
    

    textNotif = f'''
<b>🔔 Внимание</b>

💬 У администрации появился вопрос касаемо вашей заявки на обмен 

🆔 Заявки: <code>{exchangeData["uniq_id"]}</code>
🔁 Направление: <code>{exchangeData["pair_json"]["name_pair"]}</code>

Напишите в бота <a href="https://t.me/DexObmenHelp_bot">технической поддержки</a> с текстом:

<code>Здравствуйте, пишу по уведомлению от бота
🆔 Заявки: <code>{exchangeData["uniq_id"]}</code>
🔁 Направление: <code>{exchangeData["pair_json"]["name_pair"]}</code>
</code>

<i>👆🏻 Текст выше можно скопировать по нажатию 👆🏻</i>
'''

    try:
        await bot.send_message(exchangeData['user_id'], textNotif)
    except Exception as e:
        logger.error(e)
        return call.answer('Что то пошло не так, возможно, пользователь заблокировал бота или его аккаунт был заблокирован')

    return call.message.reply('🔔 Уведомление было отправлено пользователю')
    




@adminRouter.callback_query(F.data.startswith('openticketss_'))
async def openticketss_Func(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]
    
    async with BotDB() as db:
        exchangeData = await db.getExchangeProccess(uniq_id)

    logger.info(exchangeData['status'])

    loadPair = json.loads(exchangeData['pair_json'])
    reqGet = json.loads(exchangeData['requisits_get'])

    exchangeData['pair_json'] = loadPair
    exchangeData['requisits_get'] = reqGet

    match exchangeData['status']:

        case 'wait_fiat':
            
            text = await ticketDefaultTextSell(uniq_id)
            key = takeSellKey(uniq_id)

        case 'wait_send_fiat':

            if exchangeData['support_id'] != call.from_user.id:
                return call.answer('Эту заявку обрабатывает другой оператор', True)

            text = await ticketDefaultTextSell(uniq_id)
            addText = f'\n🔹 Обрабатывает: <code>{exchangeData["support_name"]} ({exchangeData["support_id"]})</code>'

            text = text + addText

            key = preProcessExcSellKey(uniq_id, exchangeData["requisits_get"]["response"]["payments"][0]["payment_address"])

        case 'success': 

            text = await ticketDefaultTextSell(uniq_id)
            addText = f'\n🔹 Обрабатывает: <code>{exchangeData["support_name"]} ({exchangeData["support_id"]})</code>\n\n🟩 Заявка успешно обработана'

            text = text + addText

            key = postViewExchangeSell(uniq_id)

        case 'cancel_admin':

            text = await ticketDefaultTextSell(uniq_id)
            addText = f'\n🔹 Обрабатывает: <code>{exchangeData["support_name"]} ({exchangeData["support_id"]})</code>\n\n🟥 Заявка отменена'

            text = text + addText

            key = deadTicketSell(uniq_id)

        case 'close_expired':

            text = await ticketDefaultTextSell(uniq_id)

            if exchangeData["support_id"] == None:
                addText = '\n🟥 Заявка отменена по истечению времени'

            else:
                addText = f'\n🔹 Обрабатывает: <code>{exchangeData["support_name"]} ({exchangeData["support_id"]})</code>\n\n🟥 Заявка отменена по истечению времени'

            text = text + addText

            key = deadTicketSell(uniq_id)

        case 'cancel_user':
            

            text = await ticketDefaultTextSell(uniq_id)

            if exchangeData["support_id"] == None:
                addText = '\n🟥 Заявка отменена по истечению времени'

            else:
                addText = f'\n🔹 Обрабатывает: <code>{exchangeData["support_name"]} ({exchangeData["support_id"]})</code>\n\n🟥 Заявка отменена пользователем'

            text = text + addText

            key = deadTicketSell(uniq_id)

        case 'wait_crypto':

            addText = '\n⏳ Пользователь оплачивает\n\nНе нужно брать заявку без соглашения юзера'
            text = text + addText

            key = takeSellKey(uniq_id)


    return call.message.edit_text(text, reply_markup=key)





@adminRouter.callback_query(F.data.startswith('checkuserticketss_'))
async def checkuserticketFunc(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        exchangeProccess = await db.getExchangeProccess(uniq_id)
        user = await db.getUser(exchangeProccess['user_id'])
        promos = await db.getUsagePromoUser(user['user_id'])

    logger.info(exchangeProccess)

    if user['refferer'] is None:
        text_ref = 'никто'

    else:
        async with BotDB() as db:
            userRef = await db.getUser(user['refferer'])
            
        text_ref = f'''{userRef["name"]} (<code>{userRef["user_id"]}</code>)'''

    verif = 'пройдена' if user['verif'] == 1 else 'не пройдена'

    text = f'''
{user["name"]} (<code>{user["user_id"]}</code>)
@{user["username"]}

🕰 Дата регистрации: {user["date_registered"]}

📇 Верификация: <code>{verif}</code>

💸 Бонусный баланс: <code>{user["balance"]}</code>
🎟 Всего промокодов активировано: {len(promos)}
🤝 Этого пользователя пригласил: {text_ref}

🔁 Всего обменов: <code>{user["exchanges"]}</code>
✅ Завершенных: <code>{user["exchanges_success"]}</code>
❌ Отмененных: <code>{user["exchanges_false"]}</code>
'''
    await call.message.edit_text(text, reply_markup = viewUserFiatKey(uniq_id))


