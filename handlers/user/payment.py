from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import *
from typing import Any, Dict, Union
from loader import *
from keyboards.reply.usermainkey import *
from keyboards.inline.userinlinekey import *
from loguru import logger
from utils.misc_func.messagefunc import *
from typing import *
from states.user_state import *
from states.up_balance_state import *

from data.config import SUBCRIPTIONS_PRICES, SUBCRIPTIONS_PRICES_STRING, PRICE_DEVICE, PAY_METHODS

@userRouter.callback_query(F.data=='finance')
@userRouter.message(F.text=='Финансы')
async def finance_menu_handler(upd: Message|CallbackQuery, state: FSM):

    await state.clear()
    
    user = await db.get_user_info(upd.from_user.id)

    text = f'''
<tg-emoji emoji-id="5400244917370909491">👛</tg-emoji> <b>Финансы</b>

<tg-emoji emoji-id="5247161451033951599">💷</tg-emoji> <b>Баланс</b>: <code>{user["balance"]}₽</code>
<tg-emoji emoji-id="5400319018441663703">👥</tg-emoji> <b>Рефералов</b>: <code>0</code>

<tg-emoji emoji-id="6048880743952683115">💸</tg-emoji> <b>Доступные методы пополнения</b>
 <tg-emoji emoji-id="5791755057829514922">↘️</tg-emoji> <tg-emoji emoji-id="5213403875670765022">💳</tg-emoji> <i>Карты</i> <tg-emoji emoji-id="5217961106554769883">🔸</tg-emoji> <i>СБП</i> <tg-emoji emoji-id="5206489137238002865">⚪️</tg-emoji> <i>Крипта</i>
'''
    
    match upd:
        case Message():
            return upd.answer(text, reply_markup=finance_menu_key())
        case CallbackQuery():
            return upd.message.edit_text(text, reply_markup=finance_menu_key())



@userRouter.callback_query(F.data=='up_balance')
async def asidjaiofj(call: CallbackQuery, state: FSM):
   
    text = f'''
<tg-emoji emoji-id="5247161451033951599">⭐️</tg-emoji> <b>Пополнение баланса</b>

<tg-emoji emoji-id="5400264863199032231">💳</tg-emoji> <i>Введите сумму пополнение в рублях</i>
'''

    await state.set_state(topUpBalance.amount)

    key = backUserCall('finance')

    return call.message.edit_text(text, reply_markup=key)

@userRouter.callback_query(F.data=='select_paymethod_fsm', topUpBalance.go_to_pay)
@userRouter.message(topUpBalance.amount)
async def enter_amount_handler(upd: Message|CallbackQuery, state: FSM):

    match upd:
        case Message():

            amount = upd.text

            if check_positive_number(str(amount)):
                await state.update_data(amount=float(amount))

            else:
                await state.set_state(topUpBalance.amount)
                text = f'''
<tg-emoji emoji-id="5247161451033951599">⭐️</tg-emoji> <b>Пополнение баланса</b>

<tg-emoji emoji-id="5436076966233010433">✖️</tg-emoji> <b>Кажется, вы ввели не число, либо оно отрицательное</b>

<tg-emoji emoji-id="5400264863199032231">💳</tg-emoji> <i>Введите сумму пополнение в рублях</i>
'''
                key = backUserCall('finance')

                return upd.answer(text, reply_markup=key)
        

            text = f'''
<tg-emoji emoji-id="5247161451033951599">⭐️</tg-emoji> <b>Пополнение баланса</b>

<tg-emoji emoji-id="5400264863199032231">💳</tg-emoji> <b>Сумма пополнения</b>: <code>{amount}₽</code>

<tg-emoji emoji-id="6048880743952683115">💸</tg-emoji> <i>Выберите метод оплаты</i>
'''
            await state.set_state(topUpBalance.method)
            
            key = payment_methods_up_balance()

            return upd.answer(text, reply_markup=key)
        
        case CallbackQuery():
            data = await state.get_data()

            if data.get('amount') == None or False:
                await state.clear()
                return upd.message.edit_text('Произошла непредвиденная ошибка, попробуйте пополнить баланс снова', reply_markup=backUserCall('finance'))
            
            amount = data.get('amount')

            text = f'''
<tg-emoji emoji-id="5247161451033951599">⭐️</tg-emoji> <b>Пополнение баланса</b>

<tg-emoji emoji-id="5400264863199032231">💳</tg-emoji> <b>Сумма пополнения</b>: <code>{amount}₽</code>

<tg-emoji emoji-id="6048880743952683115">💸</tg-emoji> <i>Выберите метод оплаты</i>
'''
            await state.set_state(topUpBalance.method)
            
            key = payment_methods_up_balance()

            return upd.message.edit_text(text, reply_markup=key)


@userRouter.callback_query(F.data.startswith('paymethod_topup'), topUpBalance.method)
async def paymethod_topup_handler(call: CallbackQuery, state: FSM):

    method = call.data.split('|')[1]
    await state.update_data(method=method)
    data = await state.get_data()

    amount = data.get('amount')

    text = f'''
<tg-emoji emoji-id="5247161451033951599">⭐️</tg-emoji> <b>Пополнение баланса</b>

<tg-emoji emoji-id="5400264863199032231">💳</tg-emoji> <b>Сумма пополнения</b>: <code>{amount}₽</code>
<tg-emoji emoji-id="6048880743952683115">💸</tg-emoji> <b>Метод оплаты</b>: <tg-emoji emoji-id="{PAY_METHODS[method]['icon_id']}">{PAY_METHODS[method]['emoji_original']}</tg-emoji> {PAY_METHODS[method]['name']}

<tg-emoji emoji-id="5244763910095014223">🚀</tg-emoji> <i>Готовы перейти к оплате?</i> 
'''
    await state.set_state(topUpBalance.go_to_pay)

    key = go_to_pay_key()

    return call.message.edit_text(text, reply_markup=key)