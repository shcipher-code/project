from aiogram.fsm.state import StatesGroup,State
from typing import Union



class setProcentUser(StatesGroup):
    user_id = State()
    procent = State()


class setRequisitsUser(StatesGroup):
    user_id = State()
    req = State()


class createCity(StatesGroup):
    name = State()

class addCoin(StatesGroup):
    names = State()
    procentage = State()
    requisits = State()
    min_amount = State()
    max_amount = State()
    

class setRequisits(StatesGroup):
    coin_id = State()
    req = State()


class setProcent(StatesGroup):
    coin_id = State()
    procent = State()


class searchUser(StatesGroup):
    user_info: Union[int, str] = State()
    listing: Union[str, int] = State()
    

class ED(StatesGroup):
    step_ = State()
    post = State()
    text = State()
    media = State()
    keyboard = State()
    time_start = State()
    type_time = State()
    value_time = State()

class createPostFaq(StatesGroup):
    text = State()
    media = State()
    keyboard = State()

class createPostHi(StatesGroup):
    text = State()
    media = State()
    keyboard = State()

class createPostSpam(StatesGroup):
    text = State()
    media = State()
    keyboard = State()



class setTimePost(StatesGroup):
    uniq_id = State()
    timeSet = State()

class autoSpamState(StatesGroup):
    uniq_id = State()
    timeSet = State()


class appendCountry(StatesGroup):
    country = State()

class editCountry(StatesGroup):
    uniq_id = State()
    country = State()


class editGetBank(StatesGroup):
    uniq_id = State()
    req = State()


class appendPair(StatesGroup):
    country = State()
    bank_out = State()
    coin = State()
    banks_get = State()
    course = State()
    limit = State()
    
class sendMsgUser(StatesGroup):
    user_id = State()
    msg = State()

class appendBankOut(StatesGroup):
    country_id = State()
    banks = State()


class appendBankGet(StatesGroup):
    country_id = State()
    banks = State()

class appendCoin(StatesGroup):
    coins = State()


class editCoint(StatesGroup):
    uniq_id = State()
    name = State()


class createCoupon(StatesGroup):
    type_ = State()
    value_ = State()
    name = State()

class finishTicket(StatesGroup):
    uniq_id = State()
    msg_id = State()
    comment = State()
    photos = State()