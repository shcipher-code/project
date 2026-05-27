from aiogram.fsm.state import StatesGroup, State
from typing import Union

class topUpBalance(StatesGroup):
    amount: int = State()
    method: str = State()
    go_to_pay: bool = State()