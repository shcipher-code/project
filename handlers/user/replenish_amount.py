from aiogram import Bot, Dispatcher, F, Router
from aiogram.types import *

from data.config import SUBCRIPTIONS_PRICES, SUBCRIPTIONS_PRICES_STRING, PRICE_DEVICE

from keyboards.reply.usermainkey import *
from keyboards.inline.userinlinekey import *

from loader import *
from loguru import logger

from states.user_state import *
from states.buy_sub_state import *

from typing import *

from utils.misc_func.messagefunc import *
from datetime import datetime, timezone
from typing import Any

from dateutil.relativedelta import relativedelta

from utils.misc_func.otherfunc import get_subscription_until, gen_id

from middlewares.rate_limit_decorator import *

def get_device_by_hwid(data: dict, hwid: str) -> dict | None:

    devices = data["response"]["devices"]

    for device in devices:

        if device["hwid"] == hwid:
            return device

    return None


def plus_month_iso(months: int = 1) -> str:
    dt = datetime.now(timezone.utc) + relativedelta(months=months)
    return dt.isoformat(timespec="milliseconds").replace("+00:00", "Z")


def pretty(data: Any) -> None:
    print(json.dumps(data, indent=4, ensure_ascii=False))


def find_by_name(items: list[dict[str, Any]], name: str) -> dict[str, Any]:
    for item in items:
        if item.get("name") == name:
            return item

    available = [item.get("name") for item in items]
    raise RuntimeError(f"Не нашёл squad '{name}'. Доступные: {available}")

async def create_user_with_squads(
    client: Remnawave,
    *,
    username: str,
    telegram_id: int | str,
    hwid_device_limit: int,
    timeline: int,
    internal_squad_name: str = "Default-Squad",
    external_squad_name: str = "Test-Squad",
) -> dict[str, Any]:
    # 1. Получаем internal squads
    internal_squads_response = await client.get("/api/internal-squads")
    internal_squads = internal_squads_response["response"]["internalSquads"]

    internal_squad = find_by_name(internal_squads, internal_squad_name)
    internal_squad_uuid = internal_squad["uuid"]

    # 2. Получаем external squads
    external_squads_response = await client.get("/api/external-squads")
    external_squads = external_squads_response["response"]["externalSquads"]

    external_squad = find_by_name(external_squads, external_squad_name)
    external_squad_uuid = external_squad["uuid"]

    expireAt = plus_month_iso(timeline)

    json_={
            "username": username,
            "telegramId": telegram_id,
            "status": "ACTIVE",
            "expireAt": expireAt,
            "trafficLimitBytes": 0,
            "trafficLimitStrategy": "NO_RESET",
            "hwidDeviceLimit": hwid_device_limit,
            "activeInternalSquads": [internal_squad_uuid],
            "externalSquadUuid": external_squad_uuid,
        }
    
    print(json_)

    # 3. Создаём пользователя
    return await client.post(
        "/api/users",
        json={
            "username": username,
            "telegramId": telegram_id,
            "status": "ACTIVE",
            "expireAt": expireAt,
            "trafficLimitBytes": 0,
            "trafficLimitStrategy": "NO_RESET",
            "hwidDeviceLimit": hwid_device_limit,
            "activeInternalSquads": [internal_squad_uuid],
            "externalSquadUuid": external_squad_uuid,
        },
    )



async def create_sub_user(call: CallbackQuery, data: dict):

    device_count = data.get('connections')
    timeline = str(data.get('timeline_sub'))

    username_vpn = gen_id()
    count_mouth = int(timeline.split('_')[1])

    new_user = await create_user_with_squads(
        client=vpn_client, 
        username=str(username_vpn),
        telegram_id=call.from_user.id,
        hwid_device_limit=device_count,
        timeline=count_mouth
    )

    logger.info(new_user)

    sub_link = new_user['response']['subscriptionUrl']
    short_id = new_user['response']['shortUuid']
    sub_uuid = new_user['response']['uuid']

    expire_at = get_subscription_until(count_mouth)
    expireAt = datetime.now(
        ZoneInfo("Europe/Moscow")
    ) + relativedelta(months=count_mouth)

    await db.create_sub(
        user_id=call.from_user.id,
        uuid=sub_uuid,
        short_uuid=short_id,
        sub_link=sub_link,
        device_count=int(device_count),
        expire_at=expireAt
    )

    return {'sub_link': sub_link, 'expire_at': expire_at, 'device_count': device_count, 'short_id': short_id}


async def buy_of_balance(call: CallbackQuery, state: FSM, amount: float, type_: str):
    try:
        user_id = call.from_user.id
        user = await db.get_user_info(user_id)

        logger.debug(user)

        if user['balance'] < amount:
            logger.warning('Дненг не хватает')
            await call.answer('У вас недостаточно баланса', True)
            return

        data = await state.get_data()

        new_balance = user['balance'] - amount

        await db.update_user_balace(
            user_id=call.from_user.id,
            new_balance=new_balance
        )

        match type_:
            case 'sub':
                await get_sub_func(call, data)
                return
            
            case 'device':
                await get_device_func(call, data)
                return
        
    
    except Exception as e:
        logger.error(e)





async def get_sub_func(call: CallbackQuery, data: dict, provider: bool = False):
    sub = await create_sub_user(call, data)

    text = f'''
<tg-emoji emoji-id="5431537864405968494">🔥</tg-emoji> <b>Ваша подписка активирована!</b>

<tg-emoji emoji-id="5397694351042179030">🔗</tg-emoji> <b>Ссылка на подписку:</b>
{sub["sub_link"]}

<tg-emoji emoji-id="5397798422394729503">🕔</tg-emoji> <b>Работает до:</b> {sub["expire_at"]}
<tg-emoji emoji-id="5247144704956463980">📱</tg-emoji> <b>Доступно устройств:</b> {sub["device_count"]}

По ссылке вы сможете добавить VPN в приложение и посмотреть данные своей подписки.

В дальнейшем для работы с подпиской воспользуйтесь разделом:
<b><tg-emoji emoji-id="5247144704956463980">📱</tg-emoji> Подписки -> <tg-emoji emoji-id="5400066530199236104">📁</tg-emoji> Мои подписки</b>

<tg-emoji emoji-id="5246743125514288721">🔒</tg-emoji> Не передавайте ссылку другим людям — при превышении лимита устройств подключение может быть ограничено.

Если нужна помощь с настройкой, напишите в поддержку.
'''
        
    if provider:
        user = await db.get_user_info(call.from_user.id)
        referrer_id = int(user['referrer_id'])

        if referrer_id != None:
            await referral_get(user, float(data['amount']))

    key = finish_buy_sub_key(sub["short_id"])

    await call.message.edit_text(text, reply_markup=key)
    return



async def get_device_func(call: CallbackQuery, data: dict, provider: bool = False):

    sub_info_db = await db.get_sub_info_user(call.from_user.id, data['short_uuid'])
    device_count_old = sub_info_db['device_count']
    new_deivces = int(device_count_old) + int(data['connections'])
    send = await vpn_client.update_user(uuid=sub_info_db['uuid'], hwid_device_limit=new_deivces)
    await db.update_device_count(call.from_user.id, new_deivces, sub_info_db['uuid'])
    logger.info(send)

    text = f'''
<tg-emoji emoji-id="5397714704892194664">✅</tg-emoji> <b>Вы успешно докупили {data["connections"]} устройств для подписки</b> <code><tg-emoji emoji-id="5434143762798375658">🧿</tg-emoji> {data["short_uuid"]}</code>
'''
    
    key = finish_buy_sub_key(data["short_uuid"])

    if provider:
        user = await db.get_user_info(call.from_user.id)
        referrer_id = int(user['referrer_id'])

        if referrer_id != None:
            await referral_get(user, float(data['amount']))

    await call.message.edit_text(text, reply_markup=key)
    return


async def get_balance(user_id: int, data: dict):
    try:
        user = await db.get_user_info(user_id)

        logger.debug(user)

        new_balance = user['balance'] + float(data['amount'])

        await db.update_user_balace(
            user_id=user_id,
            new_balance=new_balance
        )
        return True
    except Exception as e:
        logger.error(e)
        return False


async def referral_get(user: dict, amount: float|int):
    
    referrer_id = int(user['referrer_id'])
    referral_procent = int(user['referal_precent'])
    amount_referrer = round(amount * (float(referral_procent)/100), 2)

    get_referrer_amount = await get_balance(referrer_id, {'amount': amount_referrer})

    if get_referrer_amount:
        text = f'''
<tg-emoji emoji-id="5400244917370909491">⭐️</tg-emoji> <b>Человек, которого вы пригласили, пополнил баланс!</b>
<tg-emoji emoji-id="5246844198979665349">📊</tg-emoji> Начислем вам <b>{amount_referrer}₽</b>!
'''
        await bot.send_message(chat_id=referrer_id, text=text)



async def add_user_balance(call: CallbackQuery, data: dict, provider: bool = False):
    add = await get_balance(call.from_user.id, data)
    if add is False:
        await call.message.edit_text('Не удалось пополнить балас, попробуйте снова или обратитесь в поддержку')
        return

    amount = float(data['amount'])

    if provider:
        user = await db.get_user_info(call.from_user.id)
        referrer_id = int(user['referrer_id'])

        if referrer_id != None:
            await referral_get(user, amount)

    text = f'''
<tg-emoji emoji-id="5400244917370909491">👛</tg-emoji> <b>Вы успешно пополнили баланс на</b> <code>{amount}₽</code>
'''
    key = backUserCall('finance')

    await call.message.edit_text(text, reply_markup=key)
    return


async def create_payment_rollypay(call: CallbackQuery, state: FSM, amount: float, type_payment: str):

    order_id = str(gen_id(16))

    create_drovider_transaction = clientRollyPay.payments.create(
        amount = str(amount),
        order_id=order_id,
        payment_currency = "RUB",
        description='NoProblem VPN | пополнение | покупка',
        customer_id="user@example.com",
        redirect_url="https://t.me/noproblem_vpn_bot/",
    )

    pay_url = create_drovider_transaction['pay_url']
    provider_payment_id = create_drovider_transaction['payment_id']

    state_name = await state.get_state()
    state_data = await state.get_data()

    product_data = {
        'state': state_name,
        'state_data': state_data,
        'type_payment': type_payment,
        'info': {
            'provider_payment_id': provider_payment_id,
            'payment_url': pay_url,
        }
    }

    await db.create_payment_order(
        user_id=call.from_user.id, 
        order_id=order_id,
        product_data=product_data,
        payment_type='type_payment',
        payment_method='rollypay',
        amount=amount)

    text = f'''
<tg-emoji emoji-id="5247161451033951599">⭐️</tg-emoji> <b>Сумма пополнения</b>: <code>{amount}₽</code>

<tg-emoji emoji-id="5397824995357386776">↪️</tg-emoji> Для оплаты перейдите по ссылке: {pay_url}
'''


    key = only_url_payment_keyboard(
        pay_url=pay_url,
        check_payment=True,
        provider='rollypay',
        order_id=order_id
    )

    await call.message.edit_text(text, reply_markup=key)
    return


async def success_payment(call: CallbackQuery, order: dict, product_data: dict):

    type_payment = product_data['type_payment']
    data = product_data['state_data']

    match type_payment:
        case 'sub':
            await get_sub_func(call, data, True)
        case 'device':
            await get_device_func(call, data, True)
        case 'topup':
            await add_user_balance(call, data, True)


@callback_cooldown(5)
@userRouter.callback_query(F.data.startswith('paymethod'))
async def paymethod_buy_controller(call: CallbackQuery, state: FSM):
    
    _, type_, pay_method = call.data.split('|')

    await state.update_data(payment_method=pay_method)

    value = await state.get_value('amount')
    state_ = await state.get_state()
    data_ = await state.get_data()

    logger.debug(value)
    logger.debug(type(state_))
    logger.debug(data_)
    logger.debug(pay_method)
    logger.debug(type_)

    amount = data_.get('amount')

    match pay_method:
        case 'balance':
            await buy_of_balance(call, state, amount, type_)

        case 'rollypay':
            await create_payment_rollypay(call, state, amount, type_)
          


@callback_cooldown(5)
@userRouter.callback_query(F.data.startswith('checkpay'))
async def checkpay_handler(call: CallbackQuery, state: FSM):

    _, provider, order_id = call.data.split('|')

    order = await db.get_payment_order_by_order_id(order_id)
    logger.info(order)
    product_data = json.loads(order['product_data'])

    provider_payment_id = product_data['info']['provider_payment_id']

    match provider:
        case 'rollypay':
            check_transaction = clientRollyPay.payments.get(provider_payment_id)
            logger.info(check_transaction)

            status = check_transaction['status']

            if status == 'paid':
                await success_payment(call, order, product_data)

            elif status == 'created':
                return call.answer('⏳ Ожидание оплаты', True)
                # await success_payment(call, order, product_data)
            
            elif status in ['expired', 'canceled']:
                return call.message.edit_text(f'''
<tg-emoji emoji-id="5400152914876461740">⚠️</tg-emoji> Ожидание оплаты истекло, если что то пошло не так напишите в техническую поддержку
<tg-emoji emoji-id="5397694351042179030">🔗</tg-emoji> ID платежа: <code>{provider_payment_id}</code>''')