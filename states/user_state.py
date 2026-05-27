from aiogram.fsm.state import StatesGroup,State
from typing import Union




class upBalance(StatesGroup):
    crypto: str = State()
    amount: Union[int, float] = State()


class withDraft(StatesGroup):
    crypto: str = State()
    amount: float = State()
    address: str = State()


class viewFeedback(StatesGroup):
    user_id: int = State()

class finishDeal(StatesGroup):
    deal_id: int = State()
    score: str = State()
    comment: str = State()


class addFeedbackClass(StatesGroup):
    deal_id: int = State()
    score: str = State()
    comment: str = State()


class openArbitrage(StatesGroup):
    deal_id: int = State()
    link: str = State()


class createDeal(StatesGroup):
    user_id: int = State()
    name: str = State()
    amount_currency: str = State()
    amount: Union[int, float] = State()
    currency: str = State()
    comission: Union[int, float] = State()
    comission_type: str = State()
    details: str = State()
    deadline: str = State()


class openUserProfileDeal(StatesGroup):
    user_info: Union[int, str] = State()
    