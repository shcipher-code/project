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


status_dict = {'wait_crypto': 'ожидание поступления крипты', 'waiting_take': 'ожидание оплаты', 
                'cancel_user': 'отменено пользователем', 'close_expired': 'отменено по истечению времени',
                'cancel_admin': 'отменено рператором', 'payed_user': 'обработка операторами', 'wait_send_fiat': 'обработка операторами',
                'success': 'успешно завершено', 'wait_fiat': 'обработка операторами', 'waiting_send': 'ожидание оплаты пользователм'}

async def ticketDefaultText(exchangeData) -> str:

    loadPair = json.loads(exchangeData['pair_json'])
    reqGet = json.loads(exchangeData['requisits_get'])

    exchangeData['pair_json'] = loadPair

    async with BotDB() as db:
        try:
            reqDB = await db.getReqForUser(reqGet['card_drop'], reqGet['sbp_drop'])
            exchangeData['requisits_get'] = reqDB

            card = exchangeData["requisits_get"]["card"]["card_number"]
            card_bank = exchangeData["requisits_get"]["card"]["bank_name"]

            sbp = exchangeData["requisits_get"]["sbp"]["sbp_number"]
            sbp_bank = exchangeData["requisits_get"]["sbp"]["bank_name"]


        except Exception as e:
            logger.error(e)
            
            exchangeData['requisits_get'] = reqGet

            card = exchangeData["requisits_get"]["card"]
            card_bank = exchangeData["requisits_get"]["bank"]

            sbp = exchangeData["requisits_get"]["sbp"]
            sbp_bank = exchangeData["requisits_get"]["bank"]

    method = 'карта' if exchangeData['method_pay'] == 'card' else 'СБП'

    profitAdmin = float(exchangeData["crypto_amount"]) * float(exchangeData["pair_json"]['course'])


    if exchangeData["pair_json"]["crypto_full_name"].lower() == 'ltc' and exchangeData["tx_id"] != None:
        tx_link = f'https://blockchair.com/ru/litecoin/transaction/{exchangeData["tx_id"]}'

    elif exchangeData["pair_json"]["crypto_full_name"].lower() == 'btc' and exchangeData["tx_id"] != None:
        tx_link = f'https://www.blockchain.com/explorer/transactions/btc/{exchangeData["tx_id"]}'

    else:
        tx_link = ''

    if exchangeData["tx_id"] != None:
        tx_text = f'\n🔗 Хэш транзакции: <code>{exchangeData["tx_id"]}</code>\n{tx_link}'
    else:
        tx_text = ''

    async with BotDB() as db:
        user: dict|None = await db.getUser(exchangeData["user_id"])
        waitPayments = await db.userNotFinishExchanges(exchangeData["user_id"])

    text = f'''
<b>🟢 Покупка крипты 🟢</b>

🆔 Заявки: <code>{exchangeData["uniq_id"]}</code>
🔁 Направление: <code>{exchangeData["pair_json"]["name_pair"]}</code>
💰 К отправке: <code>{format_number(exchangeData["crypto_amount"])} {exchangeData["pair_json"]["crypto_full_name"]}</code>
👛 Адрес отправки: <code>{exchangeData["address_send"]}</code>

🏷 Статус заявки: {status_dict[exchangeData["status"]]}
⏳ Дата создания: {exchangeData["date_create"]}

🔁 Всего обменов: <code>{user["exchanges"]}</code>
✅ Завершенных: <code>{user["exchanges_success"]}</code>
⏳ В ожидании: <code>{len(waitPayments)}</code>
❌ Отмененных: <code>{user["exchanges_false"]}</code>

🎟 Списано бонусов: <code>{exchangeData["bonus_amount"]}</code>
💸 К получению <code>{exchangeData["clear_amount"]}р</code>
💲 Реальная стоимость: <code>{round(profitAdmin, 2)}</code>
♻️ Чистая прибыль: <code>{round(float(exchangeData["clear_amount"]) - profitAdmin, 2)}</code>
💱 Курс на момент обмена: <code>{round(float(exchangeData["pair_json"]['course']), 2)}</code>

💳 Метод оплаты: <code>{method}</code>

💳 Карта
<b>└</b> <code>{card}</code>

📲 СБП
<b>└</b> <code>{sbp}</code> (<i>{sbp_bank}</i>)
'''
    text += tx_text
    
    return text


async def ticketDefaultTextSell(exchangeData) -> str:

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

    first_text = tx_link if exchangeData.get('method_pay') != 'not_full_paid' else '‼️ <b>Внимание, это заявка с перерасчетом суммы, смотрите поступление средств</b>'
    logger.warning('ДО СЮДАВА ДОШЕЛ')

    async with BotDB() as db:
        user: dict|None = await db.getUser(exchangeData["user_id"])
        waitPayments = await db.userNotFinishExchanges(exchangeData["user_id"])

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



@adminRouter.message(F.text=='⏳ Заявки в ожидании')
async def waitExchangesFUnc(msg: Message, state: FSM):

    async with BotDB() as db:
        excList: list[dict] = await db.notFInishExchanges()

    excList.reverse()

    logger.info(excList)

    key = viewerExcKey(excList[0:5], 0, len(excList[:5]), excList)

    text = f'''
<b>⏳ Заявки в ожидании</b>

Здесь Вы можете посмотреть все заявки, которые находятся в ожидании
'''

    return msg.answer(text, reply_markup=key)

 
    
@adminRouter.callback_query(F.data.startswith('listtc_tx_next_'))
async def listCityFunc(call: CallbackQuery, state: FSM):
    
    step = int(call.data.replace('listtc_tx_next_', ''))
    
    await state.clear()
    
    async with BotDB() as db:
        excList: list[dict] = await db.notFInishExchanges()

    excList.reverse()
        
    if len(excList[step:step+5]) == 0:
        await call.answer('Это последняя страница', True)
        
    else:
        logger.info(step)
        logger.info(excList[step:step+5])
        logger.info(len(excList))
        
        # text = f'<b>🌆 Города</b>\n\n<i>Здесь Вы можете добавить, отредактировать или удалить город</i>'

        key = viewerExcKey(excList[step:step+5], step, len(excList[:step+5]), excList)
        
        await call.message.edit_reply_markup(reply_markup=key)


@userRouter.callback_query(F.data.startswith('listtc_tx_back_'))
async def listCityFunc(call: CallbackQuery, state: FSM):
    
    step = int(call.data.replace('listtc_tx_back_', ''))
    
    if step == 0:
        await call.answer('Это была последняя страница', True)
    
        logger.info(step)
    else:
        await state.clear()
        
        async with BotDB() as db:
            excList: list[dict] = await db.notFInishExchanges()

        excList.reverse()
   
        key = viewerExcKey(excList[step-5:step], step-5, len(excList[:step]), excList)
        
        await call.message.edit_reply_markup(reply_markup=key)



@userRouter.callback_query(F.data.startswith('opentc_tx_'))
async def opentc_tx_Func(call: CallbackQuery, state: FSM):

    _, _, uniq_id = call.data.split('_')

    await call.answer('Заявка была отправлена Вам')

    async with BotDB() as db:
        exchangeData = await db.getExchangeProccess(uniq_id)

    if exchangeData is None:
        return call.answer('Заявка не найдена')

    logger.info(exchangeData)

    loadPair = json.loads(exchangeData['pair_json'])
    reqGet = json.loads(exchangeData['requisits_get'])

    exchangeData['pair_json'] = loadPair
    exchangeData['requisits_get'] = reqGet

    if exchangeData['exc_type'] == 'buy':
        logger.info('BUY')

        text = await ticketDefaultText(exchangeData)

        match exchangeData['status']:

            case 'payed_user':
                
                key = takeBuyKey(uniq_id)

            case 'waiting_send':

                if exchangeData['support_id'] != call.from_user.id:
                    return call.answer('Эту заявку обрабатывает другой оператор', True)

                addText = f'\n🔹 Обрабатывает: <code>{exchangeData["support_name"]} ({exchangeData["support_id"]})</code>'

                text = text + addText

                key = preProcessExcBuyKey(uniq_id)

            case 'success': 

                addText = f'\n🔹 Обрабатывает: <code>{exchangeData["support_name"]} ({exchangeData["support_id"]})</code>\n\n🟩 Заявка успешно обработана'

                text = text + addText

                key = postViewExchange(uniq_id)

            case 'cancel_admin':

                addText = f'\n🔹 Обрабатывает: <code>{exchangeData["support_name"]} ({exchangeData["support_id"]})</code>\n\n🟥 Заявка отменена оператором'

                text = text + addText

                key = deadTicketBuy(uniq_id)

            case 'cancel_user':

                addText = f'\n🔹 Обрабатывает: <code>{exchangeData["support_name"]} ({exchangeData["support_id"]})</code>\n\n🟥 Заявка отменена пользователем'

                text = text + addText

                key = deadTicketBuy(uniq_id)

            case 'close_expired':

                if exchangeData["support_id"] == None:
                    addText = '\n🟥 Заявка отменена по истечению времени'

                else:
                    addText = f'\n🔹 Обрабатывает: <code>{exchangeData["support_name"]} ({exchangeData["support_id"]})</code>\n\n🟥 Заявка отменена по истечению времени'

                text = text + addText

                key = deadTicketBuy(uniq_id)

            case 'waiting_take':
                addText = '\n⏳ Пользователь оплачивает\n\nНе нужно брать заявку без соглашения юзера'

                text = text + addText
                key = takeBuyKey(uniq_id)

            
    else:
        logger.info('SELL')
        text = await ticketDefaultTextSell(exchangeData)
        logger.info(exchangeData['status'])
        match exchangeData['status']:

            case 'wait_fiat':
                
                key = takeSellKey(uniq_id)

            case 'wait_send_fiat':

                if exchangeData['support_id'] != call.from_user.id:
                    return call.answer('Эту заявку обрабатывает другой оператор', True)


                addText = f'\n🔹 Обрабатывает: <code>{exchangeData["support_name"]} ({exchangeData["support_id"]})</code>'

                text = text + addText

                key = preProcessExcSellKey(uniq_id, exchangeData["requisits_get"]["response"]["payments"][0]["payment_address"])

            case 'success': 

                addText = f'\n🔹 Обрабатывает: <code>{exchangeData["support_name"]} ({exchangeData["support_id"]})</code>\n\n🟩 Заявка успешно обработана'

                text = text + addText

                key = postViewExchangeSell(uniq_id)

            case 'cancel_admin':

                addText = f'\n🔹 Обрабатывает: <code>{exchangeData["support_name"]} ({exchangeData["support_id"]})</code>\n\n🟥 Заявка отменена'

                text = text + addText

                key = deadTicketSell(uniq_id)

            case 'close_expired':

                if exchangeData["support_id"] == None:
                    addText = '\n🟥 Заявка отменена по истечению времени'

                else:
                    addText = f'\n🔹 Обрабатывает: <code>{exchangeData["support_name"]} ({exchangeData["support_id"]})</code>\n\n🟥 Заявка отменена по истечению времени'

                text = text + addText

                key = deadTicketSell(uniq_id)

            case 'cancel_user':
              
                addText = f'\n🔹 Обрабатывает: <code>{exchangeData["support_name"]} ({exchangeData["support_id"]})</code>\n\n🟥 Заявка отменена пользователем'

                text = text + addText

                key = deadTicketSell(uniq_id)

            case 'wait_crypto':

                addText = '\n⏳ Пользователь оплачивает\n\nНе нужно брать заявку без соглашения юзера'
                text = text + addText

                key = takeSellKey(uniq_id)

    return call.message.answer(text, reply_markup=key)


@adminRouter.callback_query(F.data.startswith('boo_'))
async def boo_FUncc(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        exchangeData = await db.getExchangeProccess(uniq_id)
    
    text = f'''
<b>☢️ Антиспам ☢️</b>

<b>⚠️ При частом использовании бота без оплаты вы будете заблокированы ⚠️</b>
    '''
    try:
        await bot.send_message(exchangeData['user_id'], text)
        return call.message.reply(f'Пугалка успешно отправлена')


    except Exception as e:
        logger.error(e)
        return call.message.reply(f'Не удалось отправить пугалку, причина: {e}')

@adminRouter.callback_query(F.data.startswith('liveuserticket_'))
async def liveuserticket_Func(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        exchangeData = await db.getExchangeProccess(uniq_id)

    if exchangeData['exc_type'] == 'buy':
        logger.info('buy_live')

        text = await ticketDefaultText(exchangeData)
        status = 'payed_user'
        key = takeBuyKey(uniq_id)

    else:
        logger.info('sell_live')

        text = await ticketDefaultTextSell(exchangeData)

        status = 'wait_fiat'
        key = takeSellKey(uniq_id)

    async with BotDB() as db:
        await db.updateExhcangeStatus(exchangeData['uniq_id'], status)
        await db.updateTimeExchange(uniq_id, get_date(True))

    return call.message.reply(text, reply_markup=key)
        

    
@adminRouter.message(F.text=='🔎 Найти заявку')
async def textSearchTicketFUnc(msg: Message, state: FSM):

    text = f'''
Вы можете в любой момент отправить боту ID заявки и он ее распознает
'''
    
    return msg.reply(text)


@adminRouter.message(IsPrivate(), F.text.regexp(r'^(?:[1-9]\d{4,7}|1\d{7})$'))
async def searchTicketIdMsgFunc(msg: Message, state: FSM):

    logger.info(f'я нашел {msg.text}')

    return msg.reply('Кажется, я нашел ID заявки, хотите открыть ее?', reply_markup=openTicketAdmin(msg.text))