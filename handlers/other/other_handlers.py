from aiogram import Bot, Dispatcher, F, Router
from aiogram.types import *
from utils.misc_func.bot_models import *
from loader import *
from datetime import datetime

from keyboards.inline.otherkey import *

from data.config import DOMAIN
from states.other_state import *
from utils.misc_func.otherfunc import validate_token
from utils.misc_func.filters import *

@userRouter.callback_query(F.data=='close_msg')
async def close_message_handler(call: CallbackQuery, state: FSM):

    await call.message.delete()