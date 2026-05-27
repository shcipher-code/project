from data.config import TOKEN, db, REMNAWAVE_TOKEN, REMNAWAVE_PANEL, REMNAWAVE_COOKIE_NAME, REMNAWAVE_COOKIE_VALUE, CHANNEL_ID, CHANNEL_LINK, ROLLYPAY_API_KEY
from aiogram import Bot
from aiogram.client.session.aiohttp import AiohttpSession
from typing import Any, Dict, Union
from services.api_session import *
from utils.misc_func.filters import *
from typing import Final

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import LinkPreviewOptions

from apscheduler.schedulers.asyncio import AsyncIOScheduler
import asyncio, pytz
from apscheduler.schedulers.background import BackgroundScheduler

from middlewares.user_agreement import *

from middlewares.middleware_users import *
from middlewares.album import *
from middlewares.throttling import *
from middlewares.channel_sub import *

from services.client_remnawave import Remnawave
from rollypay import RollyPayClient

subscription_middleware = ChannelSubscriptionMiddleware(
    channel_id=CHANNEL_ID,
    channel_url=CHANNEL_LINK,
)



userRouter = Router()
userRouter.message.filter(IsPrivate())
userRouter.callback_query.filter(IsPrivate())
userRouter.message.middleware(ExistsUserMiddleware())
userRouter.message.middleware(ThrottlingMiddleware())

userRouter.message.middleware(subscription_middleware)
userRouter.callback_query.middleware(subscription_middleware)

userRouter.message.middleware(DocumentsAcceptedMiddleware())
userRouter.callback_query.middleware(DocumentsAcceptedMiddleware())

adminRouter = Router()
adminRouter.callback_query.filter(IsPrivate())
adminRouter.message.filter(IsPrivate())
adminRouter.message.filter(IsAdmin())
adminRouter.callback_query.filter(IsAdmin())
adminRouter.message.middleware(MediaGroupMiddleware())
adminRouter.message.middleware(ExistsUserMiddleware())

_session: Final = AiohttpSession()

bot: Final[Bot] = Bot(
    token=TOKEN,
    session=_session,
    default=DefaultBotProperties(
        parse_mode=ParseMode.HTML,
        disable_notification=False,
        protect_content=False,
        allow_sending_without_reply=True,
    )
)

storage = MemoryStorage()

vpn_client = Remnawave(
        base_url=REMNAWAVE_PANEL,
        api_key=REMNAWAVE_TOKEN,
        nginx_cookie_name=REMNAWAVE_COOKIE_NAME,
        nginx_cookie_value=REMNAWAVE_COOKIE_VALUE,
    )


clientRollyPay = RollyPayClient(api_key=ROLLYPAY_API_KEY)

#     try:
#         users = await client.get_all_users()
#         print(json.dumps(users, indent=4, ensure_ascii=False))
#     finally:
#         await client.close()

# asyncio.run(main())