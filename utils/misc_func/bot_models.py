# - *- coding: utf- 8 - *-
from aiogram.fsm.context import FSMContext

from services.api_session import AsyncRequestSession
from pydantic import BaseModel

FSM = FSMContext
ARS = AsyncRequestSession

class Users(BaseModel):
    user_id: int
    name: str
    username: str
    date_registered: str
    ban: int
    admin: int
    captcha: int
    reluse: int|None
    refferer: int|None
    balance: float|int

class Balance(BaseModel):
    user_id: int
    ltc_usdt: float | int
    btc_usdt: float | int
    xmr_usdt: float | int
    usdt: float | int
    hold_ltc_usdt: float | int
    hold_btc_usdt: float | int
    hold_xmr_usdt: float | int
    hold_usdt: float | int
    all_amount: float | int
    all_hold: float | int

    