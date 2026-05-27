from apscheduler.schedulers.asyncio import AsyncIOScheduler
from utils.postgres_db import DB

db: DB = DB(
    'localhost', 5432, 'postgres',
    'rootpass', 'vpn_mvp_test'
)

TOKEN = '8633500060:AAGc488ULM3o2ibYqU2lLV9J8k9kSsNuLJE'

REMNAWAVE_TOKEN = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1dWlkIjoiMDA1MWFjMTgtOWYyNy00NTA0LWFkZDctODkyZTRhZTE3Mzg4IiwidXNlcm5hbWUiOm51bGwsInJvbGUiOiJBUEkiLCJpYXQiOjE3NzgyNjM3ODgsImV4cCI6MTA0MTgxNzczODh9.1It0-pF8iBS2N9PqmMsg0e1RgAfWznTmK85iqsr5j8w'
REMNAWAVE_PANEL = 'https://panel.noproblem-vpn.ru'
REMNAWAVE_COOKIE_NAME = "HBkoEpuZ"
REMNAWAVE_COOKIE_VALUE = "icqlxuEG"


ROLLYPAY_TERMINAL_ID = '95f90ae1-cc97-4649-a85a-f8353248f597'
ROLLYPAY_API_KEY = 'Y0MwO6mJHStv92e-NQb47Bhk47n-r8FzyGt90ku7OXU'
ROLLYPAY_SIGNING_SECRET = 'JZhZcKkg8t9XoO6yTBLYxv7Z_IvGMt7HJN76v7JVJkM'


DOMAIN = ''
ADMIN = [8797980639]

CHANNEL_ID = '@noproblem_vpn'
CHANNEL_LINK = 'https://t.me/noproblem_vpn'

BOT_TIMEZONE = "Europe/Moscow"  # Временная зона ботаun
BOT_SCHEDULER = AsyncIOScheduler(timezone=BOT_TIMEZONE)


ROLES = {'admin': 'администратор', 
        'user': 'пользователь',
        'owner': 'главный администратор'}



SUBCRIPTIONS_PRICES = {
    'mount_1': 100,
    'mount_3': 200
}

SUBCRIPTIONS_PRICES_STRING = {
    'mount_1': '1 месяц',
    'mount_3': '3 месяца',
}

PRICE_DEVICE = 70

PAY_METHODS = {
    'card': {
        'name': 'Карта', 'emoji_original': '💳', 'icon_id': '5213403875670765022'
    },
    'sbp': {
        'name': 'СБП', 'emoji_original': '🔸', 'icon_id': '5217961106554769883'
    },
    'crypto': {
        'name': 'Крипта', 'emoji_original': '⚪️', 'icon_id': '5206489137238002865'
    },

}

PAYMENT_TYPE = {
    'topup': {
        'name': 'пополнение баланса', 'emoji_priginal': '👛', 'icon_id': '5400244917370909491'
    },
    'sub': {
        'name': 'покупка подписки', 'emoji_priginal': '🛒', 'icon_id': '5397933099684226012'
    },
    'device': {
        'name': 'покупка устройств', 'emoji_priginal': '📱', 'icon_id': '5247144704956463980'
    },
    'renewal': {
        'name': 'продление подписки', 'emoji_priginal': '🪙', 'icon_id': '5400184856548240219'
    },
    'withdraft': {
        'name': 'вывод средств', 'emoji_priginal': '💷', 'icon_id': '5247161451033951599'
    },
    'referral': {
        'name': 'выплата за реферала', 'emoji_priginal': '👥', 'icon_id': '5400319018441663703'
    }
}