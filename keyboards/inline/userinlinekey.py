from aiogram.types import *
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import *
from aiogram import Bot, Dispatcher, F, Router
from aiogram.types.web_app_info import WebAppInfo
import random, json


def referral_key(url):
	key = InlineKeyboardBuilder()

	key.row(
		InlineKeyboardButton(text='Копировать', copy_text=CopyTextButton(text=str(url)), icon_custom_emoji_id='5397694351042179030'),
	)
	key.row(
		InlineKeyboardButton(text='Поделиться', url=f"https://t.me/share/url?url={url}", icon_custom_emoji_id='5397824995357386776')
	)

	return key.as_markup()


def policy_accept_keyboard():
	key = InlineKeyboardBuilder()

	key.row(
		InlineKeyboardButton(
			text='Политика конфиденциальности',
			url='https://telegra.ph/Politika-konfidencialnosti-04-01-26',
			icon_custom_emoji_id='5399817838707895456'
		)
	)
	key.row(
		InlineKeyboardButton(
			text='Пользовательское соглашение',
			url='https://telegra.ph/Polzovatelskoe-soglashenie-04-01-19',
			icon_custom_emoji_id='5399817838707895456'
		)
	)
	key.row(
		InlineKeyboardButton(
			text='Принять',
			callback_data='accept_policies',
			icon_custom_emoji_id='5397714704892194664'
		)
	)

	return key.as_markup()


userProfile = InlineKeyboardBuilder()
userProfile.row(InlineKeyboardButton(text='👛 Пополнить баланс', callback_data=f'payment', style='success'))
userProfile.row(InlineKeyboardButton(text='🎟 Ввести промокод', callback_data=f'enter_promocode', style='primary'))
userProfile = userProfile.as_markup()


userConnectionsKey = InlineKeyboardBuilder()
userConnectionsKey.row(
	InlineKeyboardButton(
		text='Мои подписки', 
		callback_data=f'my_subscriptions',
		style='primary',
		icon_custom_emoji_id='5400066530199236104'
	)
)
userConnectionsKey.row(
	InlineKeyboardButton(
		text='Приобрести', 
		callback_data=f'buy_subscription',
		style='success',
		icon_custom_emoji_id='5397933099684226012'
	)
)
userConnectionsKey = userConnectionsKey.as_markup()

def subscribe_keyboard(channel_url: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Подписаться на канал",
                    url=channel_url,
					icon_custom_emoji_id='5397824995357386776'
                )
            ],
            [
                InlineKeyboardButton(
                    text="Проверить подписку",
                    callback_data="check_subscription",
					icon_custom_emoji_id='5400095177631097472'
                )
            ],
        ]
    )



def calculator_post_connect_key(count_device: int, short_uuid: str):
	key = InlineKeyboardBuilder()
	key.row(
		InlineKeyboardButton(
			text=' ',
			callback_data=f'postdevice|remove|{short_uuid}',
			style='danger',
			icon_custom_emoji_id='5397941251532139203'
		),
		InlineKeyboardButton(text=f'Кол-во: {count_device}', callback_data='_'),
		InlineKeyboardButton(
			text=' ',
			callback_data=f'postdevice|add|{short_uuid}',
			style='success',
			icon_custom_emoji_id='5397906878908868839'
		)
	)

	key.row(
		InlineKeyboardButton(
			text='⬅️ Назад',
			callback_data=f'opensub|{short_uuid}'
		),
		InlineKeyboardButton(
			text='Продолжить ➡️',
			callback_data=f'done_set_postdevice|{short_uuid}',
			style='primary'
		)
	)
	return key.as_markup()


def calculator_connect_key(count_device: int):
	key = InlineKeyboardBuilder()
	key.row(
		InlineKeyboardButton(
			text=' ',
			callback_data='device_remove',
			style='danger',
			icon_custom_emoji_id='5397941251532139203'
		),
		InlineKeyboardButton(text=f'Кол-во: {count_device}', callback_data='_'),
		InlineKeyboardButton(
			text=' ',
			callback_data='device_add',
			style='success',
			icon_custom_emoji_id='5397906878908868839'
		)
	)
	key.row(
		InlineKeyboardButton(
			text='⬅️ Назад',
			callback_data='buy_subscription'
		),
		InlineKeyboardButton(
			text='Продолжить ➡️',
			callback_data='done_set_device',
			style='primary'
		)
	)
	return key.as_markup()



def timeline_sub(sub_price: dict):
	key = InlineKeyboardBuilder()
	key.row(
		InlineKeyboardButton(
			text=f'1 месяц | {sub_price["mount_1"]}₽',
			callback_data='timeline_sub|mount_1',
			icon_custom_emoji_id='5399874210153654744'
		)
	)
	key.row(
		InlineKeyboardButton(
			text=f'3 месяца | {sub_price["mount_3"]}₽',
			callback_data='timeline_sub|mount_3',
			icon_custom_emoji_id='5399874210153654744'		   
		)
	)
	key.row(InlineKeyboardButton(text='Вернуться', callback_data='subscriptions', icon_custom_emoji_id='5247012995489363461'))
	return key.as_markup()



def backUserCall(call):
	key = InlineKeyboardBuilder()
	key.row(InlineKeyboardButton(text='Назад', callback_data=str(call), icon_custom_emoji_id='5247012995489363461'))
	return key.as_markup()

close_msg_key = InlineKeyboardBuilder()
close_msg_key.row(InlineKeyboardButton(text='❌ Закрыть', callback_data='close_msg', style='danger'))
close_msg_key = close_msg_key.as_markup()


def support_links_key(support_link: str, cooperation_link: str):
	key = InlineKeyboardBuilder()
	key.row(InlineKeyboardButton(
		text = '🤖 Бот поддержки',
		url=support_link
	))
	key.row(InlineKeyboardButton(
		text = '👤 Сотрудничество',
		url=cooperation_link
	))
	return key.as_markup()


def payment_methods_buy(type_: str, balance_success: bool = False):
	key = InlineKeyboardBuilder()

	if balance_success:
		key.row(InlineKeyboardButton(
			text='Баланс бота', callback_data=f'paymethod|{type_}|balance', icon_custom_emoji_id='5400244917370909491'
			),
			InlineKeyboardButton(
				text='СБП | Крипта', callback_data=f'paymethod|{type_}|rollypay', icon_custom_emoji_id='5400056531515371651'
			)	
		)
	else:
		key.row(
			InlineKeyboardButton(
				text='СБП | Крипта', callback_data=f'paymethod|{type_}|rollypay', icon_custom_emoji_id='5400056531515371651'
			)	
		)

	
	key.row(InlineKeyboardButton(text='Вернуться', callback_data='subscriptions', icon_custom_emoji_id='5247012995489363461'))
	return key.as_markup()



def finish_buy_sub_key(short_id: str):
	key = InlineKeyboardBuilder()

	key.row(InlineKeyboardButton(
			text='Управление подпиской', callback_data=f'opensub|{short_id}', style='success', icon_custom_emoji_id='5434143762798375658'
		))
	key.row(InlineKeyboardButton(
			text='На главную', callback_data=f'subscriptions', style='primary', icon_custom_emoji_id='5247012995489363461'
		))
	return key.as_markup()


def finance_menu_key():
	key = InlineKeyboardBuilder()

	key.row(InlineKeyboardButton(
			text='Пополнить баланс',
			callback_data=f'up_balance',
			icon_custom_emoji_id='5247161451033951599'
		)
	)
	key.row(InlineKeyboardButton(
			text='Активировать промокод',
			callback_data=f'activate_promocode',
			icon_custom_emoji_id='5399817838707895456'
		)
	)

	return key.as_markup()


def payment_methods_up_balance():
	key = InlineKeyboardBuilder()

	key.row(
		InlineKeyboardButton(
			text='СБП | Крипта', callback_data='paymethod|topup|rollypay', icon_custom_emoji_id='5213403875670765022'
		)
	)

	key.row(
		InlineKeyboardButton(
			text='Назад', callback_data='up_balance', icon_custom_emoji_id='5247012995489363461'
		)
	)

	return key.as_markup()


def go_to_pay_key():
	key = InlineKeyboardBuilder()	

	key.row(
		InlineKeyboardButton(text='Перейти к оплате', callback_data='go_to_pay', icon_custom_emoji_id='5244763910095014223')
	)
	key.row(
		InlineKeyboardButton(text='Назад', callback_data='select_paymethod_fsm', icon_custom_emoji_id='5247012995489363461')
	)

	return key.as_markup()




def my_subs_list_key(subs: list[dict], start_count: int = 0, step_count: int = 0, allSubs: int = 0):

	key = InlineKeyboardBuilder()

	for sub in subs:
		key.row(InlineKeyboardButton(text=str(sub['short_uuid']), callback_data=f'opensub|{sub["short_uuid"]}', icon_custom_emoji_id='5434143762798375658', style='success'))
			
	key.row(InlineKeyboardButton(text='Назад', callback_data=f'list_subs|back_{start_count}', icon_custom_emoji_id='5247012995489363461', style='primary'),
			
			InlineKeyboardButton(text=f'{step_count}/{allSubs}', callback_data=f'kkkk', icon_custom_emoji_id='5397587028399384554'),
			
			InlineKeyboardButton(text='Вперед', callback_data=f'list_subs|next_{step_count}', icon_custom_emoji_id='5244949375372787088', style='primary')
	)
	key.row(InlineKeyboardButton(text='Вернуться', callback_data=f'subscriptions', icon_custom_emoji_id='5399976537749485457'))

	return key.as_markup()


def sub_action_key(short_uuid: str, sub_link: str):
	key = InlineKeyboardBuilder()
	key.row(
		InlineKeyboardButton(text='Копировать', copy_text=CopyTextButton(text=str(sub_link)), icon_custom_emoji_id='5397694351042179030'),
		InlineKeyboardButton(text='Перейти', url=str(sub_link), icon_custom_emoji_id='5397824995357386776'),
	)
	key.row(InlineKeyboardButton(text='Управление девайсами', callback_data=f'device_acttion|{short_uuid}', icon_custom_emoji_id='5247144704956463980'))
	key.row(InlineKeyboardButton(text='Продлить подписку', callback_data=f'deviextend_sub|{short_uuid}', icon_custom_emoji_id='5400056531515371651'))
	key.row(InlineKeyboardButton(text='К подпискам', callback_data=f'my_subscriptions', icon_custom_emoji_id='5399976537749485457'))

	return key.as_markup()



def devices_key(device_list: list[dict], short_uuid: str):
	key = InlineKeyboardBuilder()

	key.row(
		InlineKeyboardButton(
			text='Докупить устройство', callback_data=f'postbuy_device|{short_uuid}', icon_custom_emoji_id='5397933099684226012', style='success'
		)
	)

	for device in device_list:
		key.row(
			InlineKeyboardButton(
				text=f"{device['platform']} {device['osVersion']}", callback_data=f'hw:{device['hwid']}:{short_uuid}', icon_custom_emoji_id='5400095177631097472', style='primary'
			),
		)

	key.row(
		InlineKeyboardButton(
			text='Вернуться', callback_data=f'opensub|{short_uuid}', icon_custom_emoji_id='5399976537749485457'
		)
	)

	return key.as_markup()


def device_delete_key(hwid: str, short_uuid: str):
	key = InlineKeyboardBuilder()

	key.row(
		InlineKeyboardButton(
			text='Вернуться', callback_data=f'device_acttion|{short_uuid}', icon_custom_emoji_id='5399976537749485457'
		),
		InlineKeyboardButton(
			text='Отвязать', callback_data=f'deld:{hwid}:{short_uuid}', icon_custom_emoji_id='5397657268294544393', style='danger'
		)
	)

	return key.as_markup()



def delete_device_two_factor(short_uuid: str, hwid: str):
	key = InlineKeyboardBuilder()

	key.row(
		InlineKeyboardButton(
			text='Вернуться', callback_data=f'hw:{hwid}:{short_uuid}', icon_custom_emoji_id='5399976537749485457'
		),
		InlineKeyboardButton(
			text='Да, отвязать', callback_data=f'sdeld:{hwid}:{short_uuid}', icon_custom_emoji_id='5397657268294544393', style='danger'
		)
	)
	return key.as_markup()



def only_url_payment_keyboard(pay_url: str, check_payment: bool = False, provider: str = None, order_id: str = None):
	key = InlineKeyboardBuilder()
	key.row(
		InlineKeyboardButton(
			text='Перейти для оплаты',
			url=pay_url,
			icon_custom_emoji_id='5397824995357386776'
		)
	)
	if check_payment:
		key.row(
			InlineKeyboardButton(
				text='Проверить оплату',
				callback_data=f'checkpay|{provider}|{order_id}',
				icon_custom_emoji_id='5400095177631097472'
			)
		)
	return key.as_markup()