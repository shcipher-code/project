from aiogram import Bot, Dispatcher, F, Router
from aiogram.types import *

from data.config import SUBCRIPTIONS_PRICES, SUBCRIPTIONS_PRICES_STRING, PRICE_DEVICE

from keyboards.reply.usermainkey import *
from keyboards.inline.userinlinekey import *

from loader import *
from loguru import logger

from states.user_state import *
from states.buy_sub_state import *
from states.buy_post_device import *

from typing import *

from utils.misc_func.messagefunc import *
from datetime import datetime, timezone
from typing import Any

from dateutil.relativedelta import relativedelta

from utils.misc_func.otherfunc import get_subscription_until, gen_id

import json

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


def text_calculator_handler(count_device: str, timeline: str):

    price_sub = SUBCRIPTIONS_PRICES[timeline] + ((count_device - 3) * PRICE_DEVICE)

    text = f"""
<tg-emoji emoji-id="5397933099684226012">⭐️</tg-emoji> <b>Покупка подписки</b>

<tg-emoji emoji-id="5397798422394729503">🕔</tg-emoji> <b>Период подписки</b>: <code>{SUBCRIPTIONS_PRICES_STRING[timeline]}</code>
<tg-emoji emoji-id="5247144704956463980">📱</tg-emoji> <b>Устройтв в подписке</b>: {count_device}
<tg-emoji emoji-id="5400264863199032231">💳</tg-emoji> <b>Стоимость</b>: {price_sub}

<tg-emoji emoji-id="5397714704892194664">✅</tg-emoji> <i>Вместе с подпиской идет 3 устройства</i>

<tg-emoji emoji-id="5246844198979665349">📊</tg-emoji> За <b>каждое</b> дополнительное устройство <b>доплата {PRICE_DEVICE}₽</b>
"""
    return text



def text_calculator_postdevice(count_device: str, price_device: float, short_uuid: str):

    price_sub = count_device * price_device

    text = f"""
<tg-emoji emoji-id="5397933099684226012">⭐️</tg-emoji> <b>Докупка устройств для подписки: <code>{short_uuid}</code></b>

<tg-emoji emoji-id="5247144704956463980">📱</tg-emoji> <b>Докупить устройств</b>: {count_device}
<tg-emoji emoji-id="5400264863199032231">💳</tg-emoji> <b>Стоимость</b>: {price_sub}

<tg-emoji emoji-id="5246844198979665349">📊</tg-emoji> За <b>каждое</b> дополнительное устройство <b>доплата {price_device}₽</b>
"""
    return text





@userRouter.message(F.text=='Подписки')
@userRouter.callback_query(F.data=='subscriptions')
async def connectionsUserFunc(upd: Union[Message, CallbackQuery], state: FSM):

    text = f'''
<tg-emoji emoji-id="5434143762798375658">🧿</tg-emoji> <b>Подписки</b>

<tg-emoji emoji-id="5397824995357386776">↪️</tg-emoji> Для просмотра активных подписок — «<tg-emoji emoji-id="5400066530199236104">⭐️</tg-emoji> <b>Мои подписки</b> »

<tg-emoji emoji-id="5397824995357386776">↪️</tg-emoji> Для приобретения новых подписок — «<tg-emoji emoji-id="5397933099684226012">🛒</tg-emoji> <b>Приобрести</b> »
'''
    
    match upd:
        case Message():
            return upd.answer(text, reply_markup=userConnectionsKey)
        case CallbackQuery():
            return upd.message.edit_text(text, reply_markup=userConnectionsKey)
        case _:
            logger.warning(f'Неизвестный тип апдейта: {upd}')


@userRouter.callback_query(F.data=='buy_subscription')
async def buy_subscription_main_handler(call: CallbackQuery, state: FSM):
    await call.answer()

    await state.clear()

    text = f"""
<tg-emoji emoji-id="5397933099684226012">⭐️</tg-emoji> <b>Покупка подписки</b>

<tg-emoji emoji-id="5397798422394729503">🕔</tg-emoji> <i>Выберите период подписки</i>
"""

    await state.set_state(buySubscription.timeline_sub)

    return call.message.edit_text(text=text, reply_markup=timeline_sub(SUBCRIPTIONS_PRICES))



@userRouter.callback_query(F.data.startswith('timeline_sub'), buySubscription.timeline_sub)
async def timeline_sub_handler(call: CallbackQuery, state: FSM):

    await call.answer()

    timeline = call.data.split('|')[1]
    count_device = 3

    await state.update_data(timeline_sub=timeline)

    await state.set_state(buySubscription.connections)
    await state.update_data(connections=count_device)

    text = text_calculator_handler(count_device, timeline)
    
    key = calculator_connect_key(count_device)

    return call.message.edit_text(text, reply_markup=key)



@userRouter.callback_query(F.data.startswith('device_'), buySubscription.connections)
async def select_device_counf_handler(call: CallbackQuery, state: FSM):


    action = call.data.split('_')[1]
    data = await state.get_data()
    device_count = data.get('connections')
    timeline = data.get('timeline_sub')

    new_device_count = 0

    match action:
        case 'add':
            new_device_count = device_count + 1
        case 'remove':
            new_device_count = device_count - 1
            if new_device_count < 3:
                return call.answer('⚠️ Вы не можете выбрать меньше 3 устройств', True)
    await call.answer()
    await state.update_data(connections = new_device_count)

    text = text_calculator_handler(new_device_count, timeline)
    key = calculator_connect_key(new_device_count)

    return call.message.edit_text(text, reply_markup=key)


@userRouter.callback_query(F.data=='done_set_device', buySubscription.connections)
async def done_set_device_handler(call: CallbackQuery, state: FSM):

    await call.answer()

    data = await state.get_data()

    device_count = data.get('connections')
    timeline = data.get('timeline_sub')

    price_sub = SUBCRIPTIONS_PRICES[timeline] + ((device_count - 3) * PRICE_DEVICE)
    user = await db.get_user_info(call.from_user.id)

    user_balance = float(user['balance'])

    succes_money = user_balance > price_sub

    if succes_money:
        paymen_text = f'<b><tg-emoji emoji-id="5397714704892194664">✅</tg-emoji> Вам доступно списание средств с баланса бота</b>'
    else:
        paymen_text = f'<tg-emoji emoji-id="5398075464965267660">❌</tg-emoji> Вашего баланса не достаточно для оплаты подписки'
    
    await state.set_state(buySubscription.amount)
    await state.update_data(amount=price_sub)

    text = f"""
<tg-emoji emoji-id="5400058842207771162">❇️</tg-emoji> <b>Осталось совсем немного!</b>

<tg-emoji emoji-id="5397798422394729503">🕔</tg-emoji> <b>Период подписки</b>: <code>{SUBCRIPTIONS_PRICES_STRING[timeline]}</code>
<tg-emoji emoji-id="5247144704956463980">📱</tg-emoji> <b>Устройтв в подписке</b>: {device_count}
<tg-emoji emoji-id="5400264863199032231">💳</tg-emoji> <b>Стоимость</b>: {price_sub}

<tg-emoji emoji-id="5400244917370909491">👛</tg-emoji> <b>Ваш баланс</b>: <code>{user['balance']}р</code>
{paymen_text}

<i>Выберите метод оплаты <tg-emoji emoji-id="5431500601269711449">🔽</tg-emoji></i>
"""
    key = payment_methods_buy('sub', True)
    await state.set_state(buySubscription.payment_method)

    return call.message.edit_text(text, reply_markup=key)


@userRouter.callback_query(F.data=='my_subscriptions')
async def my_subscriptions_handler(call: CallbackQuery, state: FSM):

    await call.answer()

    subs_user: list = await db.get_all_subs_user(call.from_user.id)
    subs_user.reverse()

    text = f'''
<tg-emoji emoji-id="5400066530199236104">⭐️</tg-emoji> <b>Мои подписки</b>

<tg-emoji emoji-id="5397587028399384554">⏺️</tg-emoji> <b>Всего подписок</b>: <code>{len(subs_user)}</code>

<tg-emoji emoji-id="5400058842207771162">❇️</tg-emoji> <i>Что бы взаимодействовать с подпиской выберите ее из спика ниже</i> <tg-emoji emoji-id="5431500601269711449">🔽</tg-emoji>
'''
    
    key = my_subs_list_key(subs_user[0:5], 0, len(subs_user[:5]), len(subs_user))
    return call.message.edit_text(text, reply_markup=key)


@userRouter.callback_query(F.data.startswith('list_subs'))
async def list_subs_handler(call: CallbackQuery, state: FSM):

    

    _, data = call.data.split('|')
    type_, count = data.split('_')

    step = int(count)

    if step == 0:
        return call.answer('Это последняя страница', True)

    logger.debug(step)
    subs_user: list = await db.get_all_subs_user(call.from_user.id)
    subs_user.reverse()

    if step > len(subs_user) - 1:
        return call.answer('Это последняя страница', True)

    await call.answer()

    match type_:
        case 'back':
            key = my_subs_list_key(subs_user[step-5:step], step-5, len(subs_user[:step]), len(subs_user))
		
        case 'next':
            key = my_subs_list_key(subs_user[step:step+5], step, len(subs_user[:step+5]), len(subs_user))

    return call.message.edit_reply_markup(reply_markup=key)



@userRouter.callback_query(F.data.startswith('opensub'))
async def opensub_handler(call: CallbackQuery, state: FSM):
    
    await call.answer()

    _, short_uuid = call.data.split('|')

    sub_info_db = await db.get_sub_info_user(call.from_user.id, short_uuid)
    sub_info_panel = await vpn_client.get_subscription_by_uuid(uuid=sub_info_db['uuid'])
    devices_info = await vpn_client.get_user_hwid_devices(user_uuid=str(sub_info_db['uuid']))

    status_sub = 'активна <tg-emoji emoji-id="5397714704892194664">✅</tg-emoji>' if sub_info_panel['response']['user']['isActive'] else 'не активна <tg-emoji emoji-id="5400152914876461740">⚠️</tg-emoji>'
    days_left = sub_info_panel['response']['user']['daysLeft']
    expire_at: datetime = sub_info_db['expire_at']

    formatted_date = (
        expire_at
        .astimezone(ZoneInfo("Europe/Moscow"))
        .strftime("%d.%m.%Y %H:%M:%S")
    )

    text = f'''
<tg-emoji emoji-id="5434143762798375658">⭐️</tg-emoji> <b>Подписка</b>: <code>{short_uuid}</code>
<tg-emoji emoji-id="5400056531515371651">⚡️</tg-emoji> <b>Статус</b>: {status_sub}
<tg-emoji emoji-id="5397694351042179030">🔗</tg-emoji> <b>Ссылка</b>: {sub_info_db["sub_link"]} 

<tg-emoji emoji-id="5247144704956463980">📱</tg-emoji> <b>Девайсов</b>: {devices_info['response']['total']}/{sub_info_db["device_count"]}
<tg-emoji emoji-id="5397798422394729503">🕔</tg-emoji> <b>Действует до</b>: {formatted_date} МСК ({days_left} дней)
'''
    
    key = sub_action_key(short_uuid, sub_info_db["sub_link"])

    return call.message.edit_text(text, reply_markup=key)
	


@userRouter.callback_query(F.data.startswith('device_acttion'))
async def device_acttion_handler(call: CallbackQuery, state: FSM):

    await call.answer()

    _, short_uuid = call.data.split('|')

    sub_info_db = await db.get_sub_info_user(call.from_user.id, short_uuid)
    user_panel_id = await vpn_client.get_user_hwid_devices(user_uuid=str(sub_info_db['uuid']))
    devices_info = await vpn_client.get_user_hwid_devices(user_uuid=str(sub_info_db['uuid']))

    text = f'''
<tg-emoji emoji-id="5247144704956463980">📱</tg-emoji> <b>Девайсы</b>

<tg-emoji emoji-id="5400018353551076659">🏠</tg-emoji> <b>Подключений</b>: {devices_info['response']['total']}/{sub_info_db["device_count"]}

Что бы посмотреть подробную информацию об устройстве или отвзяать его выберите его из списка ниже <tg-emoji emoji-id="5431500601269711449">⭐️</tg-emoji>
'''

    key = devices_key(user_panel_id['response']['devices'], short_uuid)

    return call.message.edit_text(text, reply_markup=key)


@userRouter.callback_query(F.data.startswith('hw'))
async def hwid_info_handler(call: CallbackQuery, state: FSM):

    _, hwid, short_uuid = call.data.split(':')

    sub_info_db = await db.get_sub_info_user(call.from_user.id, short_uuid)
    all_hwid_sub = await vpn_client.get_user_hwid_devices(user_uuid=str(sub_info_db['uuid']))
    hwid_info = get_device_by_hwid(all_hwid_sub, hwid)

    text = f'''
<tg-emoji emoji-id="5247144704956463980">📱</tg-emoji> <b>Информация о девайсе на подписке</b>: <code>{short_uuid}</code>

<tg-emoji emoji-id="5398084115029323773">🖥</tg-emoji> <b>OS</b>: <code>{hwid_info["platform"]}</code> <code>{hwid_info["osVersion"]}</code>
<tg-emoji emoji-id="5398084115029323773">🖥</tg-emoji> <b>Модель</b>: <code>{hwid_info["deviceModel"]}</code>
<tg-emoji emoji-id="5398084115029323773">🖥</tg-emoji> <b>User-Agent</b>: <code>{hwid_info["userAgent"]}</code>
<tg-emoji emoji-id="5398084115029323773">🖥</tg-emoji> <b>HWID</b>: <code>{hwid_info["hwid"]}</code>

<i>Что бы отвязать устройство воспользуйтесь кнопкой ниже</i> <tg-emoji emoji-id="5431500601269711449">⭐️</tg-emoji>
'''
    key = device_delete_key(hwid, short_uuid)

    return call.message.edit_text(text, reply_markup=key)


@userRouter.callback_query(F.data.startswith('deld'))
async def delete_device_handler(call: CallbackQuery, state: FSM):

    _, hwid, short_uuid = call.data.split(':')

    text = f'''
<tg-emoji emoji-id="5431762035929019607">🔣</tg-emoji> <b>Вы уверены что хотите отвзять устройство с HWID</b> <code>{hwid}</code>
'''
    key = delete_device_two_factor(short_uuid, hwid)

    return call.message.edit_text(text, reply_markup=key)



@userRouter.callback_query(F.data.startswith('sdeld'))
async def sdeld_handler(call: CallbackQuery, state: FSM):

    _, hwid, short_uuid = call.data.split(':')

    sub_info_db = await db.get_sub_info_user(call.from_user.id, short_uuid)

    all_hwid_sub = await vpn_client.get_user_hwid_devices(user_uuid=str(sub_info_db['uuid']))
    old_total_hwid = all_hwid_sub['response']['total']

    new_hwid_info = await vpn_client.delete_user_hwid_device(user_uuid=sub_info_db['uuid'], hwid=hwid, extra_body=None)
    new_total_hwid = new_hwid_info['response']['total']

    if old_total_hwid > new_total_hwid:
        text = f'''
<tg-emoji emoji-id="5397657268294544393">🗑</tg-emoji> <b>Девайс успешно удален</b> <tg-emoji emoji-id="5397714704892194664">✅</tg-emoji>

Теперь вы можете вернуться обратно <tg-emoji emoji-id="5431500601269711449">⭐️</tg-emoji>
'''
        return call.message.edit_text(text, reply_markup=backUserCall(f'device_acttion|{short_uuid}'))

    else:
        text = f'''
<tg-emoji emoji-id="5400152914876461740">⚠️</tg-emoji> <b>Произошла не предвиденная ошибка, отвязать девайс не удалось, попробуйте снова</b>
'''
        return call.message.edit_text(text, reply_markup=backUserCall(f'device_acttion|{short_uuid}'))




@userRouter.callback_query(F.data.startswith('postbuy_device'))
async def postbuy_device_handler(call: CallbackQuery, state: FSM):

    _, short_uuid = call.data.split('|')

    await call.answer()

    count_device = 1

    await state.set_state(buyPostDevice.connections)
    await state.update_data(connections=count_device)

    await state.set_state(buyPostDevice.short_uuid)
    await state.update_data(short_uuid=short_uuid)

    sub_info_db = await db.get_sub_info_user(call.from_user.id, short_uuid)
    sub_info_panel = await vpn_client.get_subscription_by_uuid(uuid=sub_info_db['uuid'])

    days_left = sub_info_panel['response']['user']['daysLeft']

    expire_at: datetime = sub_info_db['expire_at']
    created_at: datetime = sub_info_db["created_at"]

    # если created_at без timezone
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)

    total_days = (expire_at - created_at).days

    calc_price = calculate_device_price(days_left=days_left, total_days=total_days, full_price=70, round_to=2)

    text = text_calculator_postdevice(count_device, calc_price, short_uuid)    
    key = calculator_post_connect_key(count_device, short_uuid)

    await state.set_state(buyPostDevice.connections)

    return call.message.edit_text(text, reply_markup=key)



@userRouter.callback_query(F.data.startswith('postdevice'), buyPostDevice.connections)
async def postdevice_count_handler(call: CallbackQuery, state: FSM):


    _, action, short_uuid = call.data.split('|')
    data = await state.get_data()
    device_count = data.get('connections')

    new_device_count = 0

    match action:
        case 'add':
            new_device_count = device_count + 1
        case 'remove':
            new_device_count = device_count - 1
            if new_device_count < 1:
                return call.answer('⚠️ Вы не можете выбрать меньше 1 устройств', True)
            
    await call.answer()
    await state.update_data(connections = new_device_count)

    sub_info_db = await db.get_sub_info_user(call.from_user.id, short_uuid)
    sub_info_panel = await vpn_client.get_subscription_by_uuid(uuid=sub_info_db['uuid'])

    days_left = sub_info_panel['response']['user']['daysLeft']

    created_at: datetime = sub_info_db["created_at"]
    expire_at: datetime = sub_info_db["expire_at"]

    # если created_at без timezone
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)

    total_days = (expire_at - created_at).days

    calc_price = calculate_device_price(days_left=days_left, total_days=total_days, full_price=70, round_to=2)

    text = text_calculator_postdevice(new_device_count, calc_price, short_uuid)    
    key = calculator_post_connect_key(new_device_count, short_uuid)

    await state.set_state(buyPostDevice.connections)

    return call.message.edit_text(text, reply_markup=key)


@userRouter.callback_query(F.data.startswith('done_set_postdevice'), buyPostDevice.connections)
async def done_set_postdevice_handler(call: CallbackQuery, state: FSM):


    logger.warning('тут')

    await call.answer()

    _, short_uuid = call.data.split('|')

    data = await state.get_data()
    device_count = data.get('connections')

    user = await db.get_user_info(call.from_user.id)
    sub_info_db = await db.get_sub_info_user(call.from_user.id, short_uuid)
    sub_info_panel = await vpn_client.get_subscription_by_uuid(uuid=sub_info_db['uuid'])

    days_left = sub_info_panel['response']['user']['daysLeft']
    expire_at: datetime = sub_info_db['expire_at']
    created_at: datetime = sub_info_db["created_at"]

    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)

    total_days = (expire_at - created_at).days

    logger.info(device_count)

    price_sub = calculate_device_price(days_left=days_left, total_days=total_days, full_price=70, round_to=2)
    price_sub = price_sub * device_count

    user_balance = float(user['balance'])

    succes_money = user_balance > price_sub

    if succes_money:
        paymen_text = f'<b><tg-emoji emoji-id="5397714704892194664">✅</tg-emoji> Вам доступно списание средств с баланса бота</b>'
    else:
        paymen_text = f'<tg-emoji emoji-id="5398075464965267660">❌</tg-emoji> Вашего баланса не достаточно для списания средств'
    

    await state.set_state(buyPostDevice.amount)
    await state.update_data(amount=price_sub)

    text = f"""
<tg-emoji emoji-id="5400058842207771162">❇️</tg-emoji> <b>Осталось совсем немного!</b>
<tg-emoji emoji-id="5397933099684226012">⭐️</tg-emoji> <b>Докупка устройств для подписки: <code>{short_uuid}</code></b>

<tg-emoji emoji-id="5247144704956463980">📱</tg-emoji> <b>Устройств</b>: {device_count}
<tg-emoji emoji-id="5400264863199032231">💳</tg-emoji> <b>Стоимость</b>: {price_sub}

<tg-emoji emoji-id="5400244917370909491">👛</tg-emoji> <b>Ваш баланс</b>: <code>{user['balance']}р</code>
{paymen_text}

<i>Выберите метод оплаты <tg-emoji emoji-id="5431500601269711449">🔽</tg-emoji></i>
"""
    key = payment_methods_buy('device', True)
    await state.set_state(buyPostDevice.payment_method)

    return call.message.edit_text(text, reply_markup=key)

