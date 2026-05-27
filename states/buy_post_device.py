from aiogram.fsm.state import StatesGroup, State
from typing import Union


class buyPostDevice(StatesGroup):
    short_uuid: str = State()
    connections: int = State()
    amount: float = State()
    payment_method: str = State()
    finish: bool = State()