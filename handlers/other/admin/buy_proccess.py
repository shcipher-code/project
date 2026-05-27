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

from services.api_bitcart import sendCrypto, getExplorers


async def ticketDefaultText(uniq_id) -> str:

    async with BotDB() as db:
        exchangeData = await db.getExchangeProccess(uniq_id)
        user = await db.getUser(exchangeData['user_id'])
        waitPayments = await db.userNotFinishExchanges(exchangeData['user_id'])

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

    async with BotDB() as db:
        tx:dict|None = await db.getHashTrans(exchangeData["uniq_id"])

    logger.warning('до сюда дошел')
    logger.warning(tx)
    

    if exchangeData["pair_json"]["crypto_full_name"].lower() == 'ltc' and exchangeData["tx_id"] != None:
        tx_link = f'https://blockchair.com/ru/litecoin/transaction/{exchangeData["tx_id"]}'

    elif exchangeData["pair_json"]["crypto_full_name"].lower() == 'btc' and exchangeData["tx_id"] != None:
        tx_link = f'https://www.blockchain.com/explorer/transactions/btc/{exchangeData["tx_id"]}'

    else:
        tx_link = ''

    logger.warning('до сюда дошел')
    

    if tx != None and exchangeData["tx_id"] != None:
        tx_text = f'\n🔗 Хэш транзакции: <code>{exchangeData["tx_id"]}</code>\n{tx_link}'
    else:
        tx_text = ''
    logger.warning('до сюда дошел')
    

    text = f'''
<b>🟢 Покупка крипты 🟢</b>

🆔 Заявки: <code>{exchangeData["uniq_id"]}</code>
🔁 Направление: <code>{exchangeData["pair_json"]["name_pair"]}</code>
💰 К отправке: <code>{format_number(exchangeData["crypto_amount"])} {exchangeData["pair_json"]["crypto_full_name"]}</code>
👛 Адрес отправки: <code>{exchangeData["address_send"]}</code>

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



@adminRouter.callback_query(F.data.startswith('takeexc_'))
async def takeexc_Func(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        exchangeData = await db.getExchangeProccess(uniq_id)
        if exchangeData['support_id'] != None:
            return call.answer('Эту заявку обрабатывает другой оператор', True)
        
        await db.updateExchangeSupport(call.from_user.first_name, call.from_user.id, uniq_id)
        await db.updateExhcangeStatus(uniq_id, 'waiting_send')
        exchangeData = await db.getExchangeProccess(uniq_id)

    logger.info(exchangeData)

    text = call.message.html_text + f'\n🔹 Обрабатывает: <code>{call.from_user.first_name} ({call.from_user.id})</code>'

    key = preProcessExcBuyKey(uniq_id)

    return call.message.edit_text(text, reply_markup = key)



@adminRouter.callback_query(F.data.startswith('presendcrypto_'))
async def presendcryptoFunc(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        exchangeData = await db.getExchangeProccess(uniq_id)

    if exchangeData['support_id'] != call.from_user.id:
        return call.answer('Эту заявку обрабатывает другой оператор', True)
    
    await call.answer('Вы уверены что хотите отправить крипту?')

    return call.message.edit_reply_markup(reply_markup=sendCryptoKey(uniq_id))


@adminRouter.callback_query(F.data.startswith('succrypo_'))
async def sendcrypto_Func(call: CallbackQuery,  state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        exchangeData = await db.getExchangeProccess(uniq_id)
        if exchangeData['support_id'] != call.from_user.id:
            return call.answer('Эту заявку обрабатывает другой оператор', True)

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

⏳ Ожидайте поступление средств на ваш кошелек: <code>{exchangeData["address_send"]}</code>

🆔 Заявки: <code>{exchangeData["uniq_id"]}</code>

💸 Начислено кэшбека: <code>{reff}</code>

📞 Если у Вас есть вопросы Вы можете обратиться в <a href="https://t.me/DexObmenHelp_bot">техническую поддержку 👈🏻</a>
'''


    key = None

    logger.info(key)

    user_id = exchangeData.get('user_id')

    async with BotDB() as db:
        await db.updateExchangesUser(user_id, 'success')
        dictUser: dict = await db.updateExhcangeStatus(uniq_id, 'success')

    try:
        ss = await bot.send_message(exchangeData['user_id'], text_user, reply_markup=key)
        print(ss.message_id)
        if dictUser['user_limit'] == True:
            try:
                await bot.send_message(dictUser['user'], '⚠️ Внимание, ваш бонусный баланс достиг лимита, что бы продолжить копить средства Вам нужно вывести то что уже накопили') 
            except Exception as e:
                logger.error(e)


        if dictUser['refferer_limit'] == True:
            try:
                await bot.send_message(dictUser['refferer'], '⚠️ Внимание, ваш бонусный баланс достиг лимита, что бы продолжить копить средства Вам нужно вывести то что уже накопили') 
            except Exception as e:
                logger.error(e)

    except Exception as e:
        logger.error(e)

    message_admin = call.message.html_text + '\n\n🟩 Заявка успешно обработана'

    logger.info(message_admin)

    return call.message.edit_text(message_admin, reply_markup=postViewExchange(uniq_id))



@adminRouter.callback_query(F.data.startswith('presuccrypo_'))
async def presuccrypoFunc(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        exchangeData = await db.getExchangeProccess(uniq_id)

    if exchangeData['support_id'] != call.from_user.id:
        return call.answer('Эту заявку обрабатывает другой оператор', True)
    
    await call.answer('Вы уверены что хотите обработать заявку?')

    return call.message.edit_reply_markup(reply_markup=sucTicketNoSendKey(uniq_id))

@adminRouter.callback_query(F.data.startswith('sendcrypto_'))
async def succrypo_Func(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        exchangeData = await db.getExchangeProccess(uniq_id)
        if exchangeData['support_id'] != call.from_user.id:
            return call.answer('Эту заявку обрабатывает другой оператор', True)

    if exchangeData['support_id'] != call.from_user.id:
        return call.answer('Эту заявку обрабатывает другой оператор', True)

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

⏳ Ожидайте поступление средств на ваш кошелек: <code>{exchangeData["address_send"]}</code>

🆔 Заявки: <code>{exchangeData["uniq_id"]}</code>

💸 Начислено кэшбека: <code>{reff}</code>

📞 Если у Вас есть вопросы Вы можете обратиться в <a href="https://t.me/DexObmenHelp_bot">техническую поддержку 👈🏻</a>

'''
    
    async with BotDB() as db:
        add = await db.addCryptoTransaction(
            uniq_id, 
            str(exchangeData["pair_json"]["crypto_full_name"]).upper(),
            float(exchangeData['crypto_amount']),
            exchangeData['address_send'],
            get_date(True)
        )

    send = await sendCrypto(
        str(exchangeData["pair_json"]["crypto_full_name"]).upper(),
        exchangeData['crypto_amount'],
        exchangeData['address_send'],
        uniq_id
    )

    logger.info(send)


    if send['error']:
        return call.message.reply(f'Ошибка при отправке крипты: <code>{send.get('message')}</code>')

    logger.info(send)

    explorers = await getExplorers()

    logger.info(explorers)

    if explorers['status']:
        explorer = explorers['data'][str(exchangeData["pair_json"]["crypto_full_name"]).lower()]
        
        logger.info(explorer)

    if send['error'] == False:

        if send['data']['tx_id'] == None or send['data']['tx_id'] == 'None':
            return call.message.reply('Не удалось получить tx_id. Проверьте транзакцию в BitCart')

        else:
            tx_id = send['data']['tx_id']

        try:
            key = txViewer(send['data']['tx_id'], str(exchangeData["pair_json"]["crypto_full_name"]))
            

        except Exception as e:
            logger.error(e)
            key = None
            

        if key == None:
            return call.message.reply('Не удалось отправить крипту')


        logger.warning('тут я сука')



        async with BotDB() as db:
            addtrans = await db.updateCryptoTransaction(uniq_id, send['data']['status'], tx_id)

        logger.info(addtrans)

        user_id = exchangeData.get('user_id')

        async with BotDB() as db:
            await db.updateExchangesUser(user_id, 'success')
            await db.updateExhcangeStatus(uniq_id, 'success')
            exchangeData = await db.getExchangeProccess(uniq_id)

        try:
            ss = await bot.send_message(exchangeData['user_id'], text_user, reply_markup=key)
            print(ss.message_id)

        except Exception as e:
            logger.error(e)

        message_admin = call.message.html_text + '\n\n🟩 Заявка успешно обработана'

        logger.info(message_admin)

        await call.message.edit_text(message_admin, reply_markup=postViewExchange(uniq_id))

        if exchangeData["pair_json"]["crypto_full_name"].lower() == 'ltc' and exchangeData["tx_id"] != None:
            tx_link = f'https://blockchair.com/ru/litecoin/transaction/{exchangeData["tx_id"]}'

        elif exchangeData["pair_json"]["crypto_full_name"].lower() == 'btc' and exchangeData["tx_id"] != None:
            tx_link = f'https://www.blockchain.com/explorer/transactions/btc/{exchangeData["tx_id"]}'

        else:
            tx_link = ''

        logger.warning('до сюда дошел')
        

        if exchangeData["tx_id"] != None:
            tx_text = f'\n🔗 Хэш транзакции: <code>{tx_id}</code>\n{tx_link}'
        else:
            tx_text = ''

        return call.message.reply(tx_text)


    else:
       return call.message.reply('Не удалось отправить крипту', True)


@adminRouter.callback_query(F.data.startswith('prefalsesend_'))
async def prefalsesendFunc(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        exchangeData = await db.getExchangeProccess(uniq_id)

    if exchangeData['support_id'] != call.from_user.id:
        return call.answer('Эту заявку обрабатывает другой оператор', True)
    
    await call.answer('Вы уверены что хотите отменить заявку?')

    return call.message.edit_reply_markup(reply_markup=cancelCryptoKey(uniq_id))



@adminRouter.callback_query(F.data.startswith('falsesend_'))
async def falsesend_Func(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        await db.updateExhcangeStatus(uniq_id, 'cancel_admin')
        exchangeData = await db.getExchangeProccess(uniq_id)

    if exchangeData['support_id'] != call.from_user.id:
        return call.answer('Эту заявку обрабатывает другой оператор', True)

    loadPair = json.loads(exchangeData['pair_json'])

    user_id = exchangeData.get('user_id')

    async with BotDB() as db:
        await db.updateExchangesUser(user_id, 'false')
        

    exchangeData['pair_json'] = loadPair

    logger.info(exchangeData)

    text_user = f'''
🔻 Ваша заявка на обмен <code>{exchangeData["pair_json"]["name_pair"]}</code> была отклонена администраторами

🆔 Заявки: <code>{exchangeData["uniq_id"]}</code>
📞 Если у Вас есть вопросы Вы можете обратиться в <a href="https://t.me/DexObmenHelp_bot">техническую поддержку 👈🏻</a>
'''
    
    await bot.send_message(exchangeData['user_id'], text_user)

    message_admin = call.message.html_text + '\n\n🟥 Заявка отменена'

    return call.message.edit_text(message_admin, reply_markup=postViewExchange(uniq_id))


@adminRouter.callback_query(F.data.startswith('prepassexc_'))
async def prepasseexcFunc(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        
        exchangeData = await db.getExchangeProccess(uniq_id)

    if exchangeData['support_id'] != call.from_user.id:
        return call.answer('Эту заявку обрабатывает другой оператор', True)
    
    await call.answer('Вы уверены что хотите передать заявку?')

    return call.message.edit_reply_markup(reply_markup=passExcKey(uniq_id))



@adminRouter.callback_query(F.data.startswith('passexc_'))
async def passexc_Func(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        exchangeData = await db.getExchangeProccess(uniq_id)

    if exchangeData['support_id'] != call.from_user.id:
        return call.answer('Эту заявку обрабатывает другой оператор', True)

    async with BotDB() as db:
        await db.updateExchangeSupport(None, None, uniq_id)
        await db.updateExhcangeStatus(uniq_id, 'payed_user')
    
    text = await ticketDefaultText(uniq_id)

    return call.message.edit_text(text, reply_markup=takeBuyKey(uniq_id))




@adminRouter.callback_query(F.data.startswith('notifuserticket_'))
async def notifuserticketFunc(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        exchangeData = await db.getExchangeProccess(uniq_id)

    if exchangeData['support_id'] != call.from_user.id:
        return call.answer('Эту заявку обрабатывает другой оператор', True)
    
    loadPair = json.loads(exchangeData['pair_json'])
    reqGet = json.loads(exchangeData['requisits_get'])


    exchangeData['pair_json'] = loadPair
    exchangeData['requisits_get'] = reqGet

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
    






@adminRouter.callback_query(F.data.startswith('openticket_'))
async def openticketFunc(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]
    
    async with BotDB() as db:
        exchangeData = await db.getExchangeProccess(uniq_id)

    match exchangeData['status']:

        case 'payed_user':
            
            text = await ticketDefaultText(uniq_id)
            key = takeBuyKey(uniq_id)

        case 'waiting_send':

            if exchangeData['support_id'] != call.from_user.id:
                return call.answer('Эту заявку обрабатывает другой оператор', True)

            text = await ticketDefaultText(uniq_id)
            addText = f'\n🔹 Обрабатывает: <code>{exchangeData["support_name"]} ({exchangeData["support_id"]})</code>'

            text = text + addText

            key = preProcessExcBuyKey(uniq_id)

        case 'success': 

            text = await ticketDefaultText(uniq_id)
            addText = f'\n🔹 Обрабатывает: <code>{exchangeData["support_name"]} ({exchangeData["support_id"]})</code>\n\n🟩 Заявка успешно обработана'

            text = text + addText

            key = postViewExchange(uniq_id)

        case 'cancel_admin':

            text = await ticketDefaultText(uniq_id)
            addText = f'\n🔹 Обрабатывает: <code>{exchangeData["support_name"]} ({exchangeData["support_id"]})</code>\n\n🟥 Заявка отменена оператором'

            text = text + addText

            key = deadTicketBuy(uniq_id)

        case 'cancel_user':

            text = await ticketDefaultText(uniq_id)
            addText = f'\n🔹 Обрабатывает: <code>{exchangeData["support_name"]} ({exchangeData["support_id"]})</code>\n\n🟥 Заявка отменена пользователем'

            text = text + addText

            key = deadTicketBuy(uniq_id)

        case 'close_expired':

            text = await ticketDefaultText(uniq_id)

            if exchangeData["support_id"] == None:
                addText = '\n🟥 Заявка отменена по истечению времени'

            else:
                addText = f'\n🔹 Обрабатывает: <code>{exchangeData["support_name"]} ({exchangeData["support_id"]})</code>\n\n🟥 Заявка отменена пользователем'

            text = text + addText

            key = deadTicketBuy(uniq_id)

        case 'waiting_take':
            addText = '\n⏳ Пользователь оплачивает\n\nНе нужно брать заявку без соглашения юзера'

            text = await ticketDefaultText(uniq_id)

            text = text + addText
            key = takeBuyKey(uniq_id)



    return call.message.edit_text(text, reply_markup=key)





@adminRouter.callback_query(F.data.startswith('checkuserticket_'))
async def checkuserticketFunc(call: CallbackQuery, state: FSM):

    uniq_id = call.data.split('_')[1]

    async with BotDB() as db:
        exchangeProccess = await db.getExchangeProccess(uniq_id)
        user = await db.getUser(exchangeProccess['user_id'])
        promos = await db.getUsagePromoUser(user['user_id'])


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
    await call.message.edit_text(text, reply_markup = viewUserCryptoKey(uniq_id))


