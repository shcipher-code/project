# - *- coding: utf- 8 - *-

from aiogram import Bot
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.utils.token import TokenValidationError, validate_token
from typing import Any, Dict, Union
from aiogram import Bot, Dispatcher, F, Router

import random, time, uuid, base64, requests, pytz, re
from datetime import datetime, timedelta
from typing import Union

from loguru import logger

from aiogram import Bot
from aiogram.types import InlineKeyboardButton, KeyboardButton, WebAppInfo, Message, InlineKeyboardMarkup, \
	ReplyKeyboardMarkup

from data.config import BOT_TIMEZONE, ADMIN
from io import BytesIO
from aiogram.types import *
from aiogram.utils.media_group import MediaGroupBuilder
from typing import *
from keyboards.inline.adminkeyinline import userMute

import requests
from utils.misc_func.bot_models import Users, Balance


from datetime import datetime
from zoneinfo import ZoneInfo
from dateutil.relativedelta import relativedelta


moscow_tz = ZoneInfo("Europe/Moscow")



def calc_all_referral_amount(data: list[dict]) -> float:
	
	amount = 0 

	for line in data:
		amount += float(line['amount'])

	return round(amount, 2)




def calculate_device_price(
    days_left: int,
    total_days: int = 30,
    full_price: int = 70,
    min_price: int = 15,
    round_to: int = 5
) -> int:
    """
    Расчет цены доп. устройства по оставшемуся сроку подписки.

    :param days_left: Сколько дней осталось
    :param total_days: Длительность подписки
    :param full_price: Полная цена устройства
    :param min_price: Минимальная цена
    :param round_to: Округление до N рублей
    :return: Цена в рублях
    """

    if days_left <= 0:
        return min_price

    # Пропорциональная цена
    price = full_price * (days_left / total_days)

    # Минимальная цена
    price = max(min_price, price)

    # Округление до ближайших round_to рублей
    price = round(price / round_to) * round_to

    return int(price)



def get_subscription_until(months: int) -> str:
    if months <= 0:
        raise ValueError("Количество месяцев должно быть больше 0")

    until = datetime.now(moscow_tz) + relativedelta(months=months)

    return until.strftime("%d.%m.%Y %H:%M МСК")



def check_positive_number(text):
    """
    Removes all spaces from a string and checks if it represents a positive number.

    Args:
        text: The input string.

    Returns:
        True if the string, after removing spaces, represents a positive number; 
        False otherwise.
    """
    processed_text = text.replace(" ", "")  # Remove all spaces
    try:
        number = float(processed_text)  # Try converting to a number
        return number > 0  # Check if it's positive
    except ValueError:
        return False  # Return False if conversion fails


def generate_short_uuid():
    """Генерирует короткий UUID, закодированный в Base64."""
    short_uuid = base64.urlsafe_b64encode(uuid.uuid4().bytes).decode('utf-8').rstrip('=')
    return short_uuid


# def generate_qrcode(address, size=500):
#     qr = qrcode.QRCode(
#         version=1,
#         error_correction=qrcode.constants.ERROR_CORRECT_H,  # Высокий уровень коррекции ошибок
#         box_size=size // 100,  # Размер ячейки QR-кода
#         border=4,
#     )
#     qr.add_data(address)
#     qr.make(fit=True)
#     img = qr.make_image(fill_color="black", back_color="white")

#     with BytesIO() as output:
#         img.save(output, format="PNG")
#         contents = output.getvalue()
#     return contents





def round_to_ten(number):
  """Округляет число до ближайшего десятка."""
  return (number // 10 + (number % 10 >= 5)) * 10


def format_number(number):
    """Форматирует число с максимальным количеством 8 знаков после запятой, удаляя конечные нули."""
    formatted_number = "{:.8f}".format(number)  # Форматируем с 8 знаками после запятой

    # Удаляем конечные нули
    if "." in formatted_number:
        integer_part, fractional_part = formatted_number.split(".")
        fractional_part = fractional_part.rstrip("0")  # Удаляем нули справа
        if fractional_part:  # Если осталась дробная часть
            formatted_number = integer_part + "." + fractional_part
        else:
            formatted_number = integer_part  # Если дробная часть пуста, оставляем только целую

    return formatted_number




def is_non_negative(x):

	try:
		x = float(x)
	except:
		return False

	if isinstance(x, int) or isinstance(x, float):
		return x >= 0
	else:
		return False





async def createMediaGroup(album: List, text: str) -> MediaGroupBuilder:
	mediaGroup = MediaGroupBuilder()
	logger.warning(album)

	if text == '' or text == None or text == 'None':
		text = None

	for m in album:
		print(m)
		type_, file_id = m.split('|')

		if m == album[-1]:
			caption = text
		else:
			caption = None

		match type_:
			case 'PHOTO':
				mediaGroup.add_photo(
					media=file_id,
					parse_mode='HTML',
					caption=caption
				)
				
			case 'VIDEO':
				mediaGroup.add_video(
					media=file_id,
					parse_mode='HTML',
					caption=caption
				)
		
	logger.info(mediaGroup)
	return mediaGroup


  
	

def generate_capthcat():
	
	emojis = [{'photo': 'dolphin.jpg', 'emoji': '🐳'}, {'photo': 'lucky.jpg', 'emoji': '🍀'}, 
		  	{'photo': 'star.jpg', 'emoji': '🌟'}, {'photo': 'basket.jpg', 'emoji': '🏀'}, 
			{'photo': 'coub.jpg', 'emoji': '🎲'}, {'photo': 'rocket.jpg', 'emoji': '🚀'}] 
	
	response = random.choice(emojis)

	return response



def check_date_ticket(date_tow: Union[str, datetime], total_minute: int):

	date_one_obj = datetime.strptime(get_date(True), '%d.%m.%Y %H:%M')
	date_two_obj = datetime.strptime(date_tow, '%d.%m.%Y %H:%M')

	time_diff = date_one_obj - date_two_obj

	minutes_passed = int(time_diff.total_seconds() / 60)

	minutes_remaining = total_minute - minutes_passed

	return {'time_passed': minutes_passed, 'time_remaining': minutes_remaining}







def calc_buy(amount: Union[int, float], course: Union[int, float], type_: str):
	'''Вычисление курса припокупке крипты'''
	if type_ == 'crypto':
		return format_rate(float(amount * course))
	else:
		return format_rate(float(amount / course))



def validate_date(date_str: str) -> bool:
	"""
	Проверяет валидность введенной даты в формате "день.месяц.год часы:минуты"
	"""
	pattern = r'^(\d{1,2})\.(\d{1,2})\.(\d{4}) (\d{1,2})\:(\d{2})$'
	match = re.match(pattern, date_str)

	if match:
		day, month, year, hour, minute = match.groups()

		# Проверка дня и месяца
		if int(day) < 1 or int(day) > 31:
			return False
		if int(month) < 1 or int(month) > 12:
			return False

		# Проверка года
		if int(year) < 1:
			return False

		# Проверка часов и минут
		if int(hour) < 0 or int(hour) > 23:
			return False
		if int(minute) < 0 or int(minute) > 59:
			return False

		return True
	else:
		return False


def check_format_keys(text):
	'''Проверка формата кнопок'''
	pattern = r'.*https?://[^ ]+' # Шаблон для проверки

	if re.match(pattern, text):
		return True
	else:
		return False


def find_link(text):
	'''Поиск ссылки в тексте'''
	link = re.search(r'http[s]?:\/\/(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', text)
	if link:
		return link.group()
	return None


def is_bot_token(value: str) -> Union[bool, Dict[str, Any]]:
	'''Проерка на валид ботов'''
	try:
		validate_token(value)
	except TokenValidationError:
		return False
	return True




def get_unix(full: bool = False) -> int:
	'''Получение текущего unix времени (True - время в наносекундах, False - время в секундах)'''
	if full:
		return time.time_ns()
	else:
		return int(time.time())
	
# from loader import ARS
# import json

# async def upload_text(arSession: ARS, text: str) -> str:
#     session = await arSession.get_session()

#     spare_pass = False
#     await asyncio.sleep(0.5)

#     try:
#         response = await session.post(
#             "http://pastie.org/pastes/create",
#             data={'language': 'plaintext', 'content': text},
#         )

#         get_link = response.url
#         if "create" in str(get_link): spare_pass = True
#     except:
#         spare_pass = True

#     if spare_pass:
#         response = await session.post(
#             "https://www.friendpaste.com",
#             json={'language': 'text', 'title': '', 'snippet': text},
#         )

#         get_link = json.loads((await response.read()).decode())['url']

#     return get_link



def get_delta(start_time: str, finish_time: str):

	dt_obj = datetime.strptime(start_time, "%d.%m.%Y %H:%M")

	match finish_time[-1]:
		case 'm':
			new_dt = dt_obj + timedelta(minutes=float(finish_time[:-1]))
		case 'd':
			new_dt = dt_obj + timedelta(days=float(finish_time[:-1]))
		case 'h':
			new_dt = dt_obj + timedelta(hours=float(finish_time[:-1]))
			
	return new_dt.strftime("%d.%m.%Y %H:%M")

	
def get_date(full: bool = True) -> str:
	'''Получение текущей даты (True - дата с временем, False - дата без времени)'''
	if full:
		return datetime.now(pytz.timezone(BOT_TIMEZONE)).strftime("%d.%m.%Y %H:%M")
	else:
		return datetime.now(pytz.timezone(BOT_TIMEZONE)).strftime("%d.%m.%Y")


def convert_date(from_time, full=True, second=True) -> Union[str, int]:
	'''Конвертация unix в дату и даты в unix'''
	if "-" in str(from_time):
		from_time = from_time.replace("-", ".")

	if str(from_time).isdigit():
		if full:
			to_time = datetime.fromtimestamp(from_time, pytz.timezone(BOT_TIMEZONE)).strftime("%d.%m.%Y %H:%M:%S")
		elif second:
			to_time = datetime.fromtimestamp(from_time, pytz.timezone(BOT_TIMEZONE)).strftime("%d.%m.%Y %H:%M")
		else:
			to_time = datetime.fromtimestamp(from_time, pytz.timezone(BOT_TIMEZONE)).strftime("%d.%m.%Y")
	else:
		if " " in str(from_time):
			cache_time = from_time.split(" ")

			if ":" in cache_time[0]:
				cache_date = cache_time[1].split(".")
				cache_time = cache_time[0].split(":")
			else:
				cache_date = cache_time[0].split(".")
				cache_time = cache_time[1].split(":")

			if len(cache_date[0]) == 4:
				x_year, x_month, x_day = cache_date[0], cache_date[1], cache_date[2]
			else:
				x_year, x_month, x_day = cache_date[2], cache_date[1], cache_date[0]

			x_hour, x_minute, x_second = cache_time[0], cache_time[2], cache_time[2]

			from_time = f"{x_day}.{x_month}.{x_year} {x_hour}:{x_minute}:{x_second}"
		else:
			cache_date = from_time.split(".")

			if len(cache_date[0]) == 4:
				x_year, x_month, x_day = cache_date[0], cache_date[1], cache_date[2]
			else:
				x_year, x_month, x_day = cache_date[2], cache_date[1], cache_date[0]

			from_time = f"{x_day}.{x_month}.{x_year}"

		if " " in str(from_time):
			to_time = int(datetime.strptime(from_time, "%d.%m.%Y %H:%M:%S").timestamp())
		else:
			to_time = int(datetime.strptime(from_time, "%d.%m.%Y").timestamp())

	return to_time


def gen_id(len_id: int = 16) -> int:
	'''Генерация уникального айди'''
	mac_address = uuid.getnode()
	time_unix = int(str(time.time_ns())[:len_id])

	return mac_address + time_unix


def gen_password(len_password: int = 16, type_password: str = "default") -> str:
	'''Генерация пароля | default, number, letter, onechar'''
	if type_password == "default":
		char_password = list("1234567890abcdefghigklmnopqrstuvyxwzABCDEFGHIGKLMNOPQRSTUVYXWZ")
	elif type_password == "letter":
		char_password = list("abcdefghigklmnopqrstuvyxwzABCDEFGHIGKLMNOPQRSTUVYXWZ")
	elif type_password == "number":
		char_password = list("1234567890")
	elif type_password == "onechar":
		char_password = list("1234567890")

	random.shuffle(char_password)
	random_chars = "".join([random.choice(char_password) for x in range(len_password)])

	if type_password == "onechar":
		random_chars = f"{random.choice('abcdefghigklmnopqrstuvyxwzABCDEFGHIGKLMNOPQRSTUVYXWZ')}{random_chars[1:]}"

	return random_chars


# Очистка текста от HTML тэгов
def clear_html(get_text: str) -> str:
	if get_text is not None:
		if "<" in get_text: get_text = get_text.replace("<", "*")
		if ">" in get_text: get_text = get_text.replace(">", "*")
	else:
		get_text = ""

	return get_text


# Очистка мусорных символов из списка
def clear_list(get_list: list) -> list:
	while "" in get_list: get_list.remove("")
	while " " in get_list: get_list.remove(" ")
	while "." in get_list: get_list.remove(".")
	while "," in get_list: get_list.remove(",")
	while "\r" in get_list: get_list.remove("\r")
	while "\n" in get_list: get_list.remove("\n")

	return get_list


def validate_time(time):
	'''проверка на валид веденного времени сделки'''
	pattern = r"^(?:\d+(d|h|m)|\d+(?:d|h|m)\s*\d+(?:d|h|m))$"
	if re.match(pattern, time):
		return True
	return False




def convert_times(get_time: int, get_type: str = "day", lang: str = 'ru') -> str:
	'''Дополнение к числу корректного времени (1 -> 1 день, 3 -> 3 дня)'''
	get_time = int(get_time)
	if get_time < 0: get_time = 0

	if get_type == "second":
		get_list_ru = ['секунда', 'секунды', 'секунд']
		get_list_en = ['second', 'seconds', 'seconds']
	elif get_type == "minute":
		get_list_ru = ['минута', 'минуты', 'минут']
		get_list_en = ['minute', 'minutes', 'minutes']
	elif get_type == "hour":
		get_list_en = ['hour', 'hours', 'hours']
		get_list_ru = ['час', 'часа', 'часов']
	elif get_type == "day":
		get_list_ru = ['день', 'дня', 'дней']
		get_list_en = ['day', 'days', 'days']
	elif get_type == "month":
		get_list_ru = ['месяц', 'месяца', 'месяцев']
		get_list_en = ['month', 'months', 'months']

	else:
		get_list = ['год', 'года', 'лет']

	if get_time % 10 == 1 and get_time % 100 != 11:
		count = 0
	elif 2 <= get_time % 10 <= 4 and (get_time % 100 < 10 or get_time % 100 >= 20):
		count = 1
	else:
		count = 2

	if lang == 'ru':
		return f"{get_time} {get_list_ru[count]}"
	else:
		return f"{get_time} {get_list_en[count]}"




def snum(amount: Union[int, float], remains: int = 2) -> str:
	'''Преобразование экспоненциальных чисел в читаемый вид (1e-06 -> 0.000001)'''
	format_str = "{:." + str(remains) + "f}"
	str_amount = format_str.format(float(amount))

	if remains != 0:
		if "." in str_amount:
			remains_find = str_amount.find(".")
			remains_save = remains_find + 8 - (8 - remains) + 1

			str_amount = str_amount[:remains_save]

	if "." in str(str_amount):
		while str(str_amount).endswith('0'): str_amount = str(str_amount)[:-1]

	if str(str_amount).endswith('.'): str_amount = str(str_amount)[:-1]

	return str(str_amount)



def to_float(get_number, remains: int = 2) -> Union[int, float]:
	'''Конвертация любого числа в вещественное, с удалением нулей в конце (remains - округление)'''
	if "," in str(get_number):
		get_number = str(get_number).replace(",", ".")

	if "." in str(get_number):
		get_last = str(get_number).split(".")

		if str(get_last[1]).endswith("0"):
			while True:
				if str(get_number).endswith("0"):
					get_number = str(get_number)[:-1]
				else:
					break

		get_number = round(float(get_number), remains)

	str_number = snum(get_number)
	if "." in str_number:
		if str_number.split(".")[1] == "0":
			get_number = int(get_number)
		else:
			get_number = float(get_number)
	else:
		get_number = int(get_number)

	return get_number



def to_int(get_number: float) -> int:
	'''Конвертация вещественного числа в целочисленное'''
	if "," in get_number:
		get_number = str(get_number).replace(",", ".")

	get_number = int(round(float(get_number)))

	return get_number



def is_number(get_number: Union[str, int, float]) -> bool:
	'''Проверка ввода на число'''
	if str(get_number).isdigit():
		return True
	else:
		if "," in str(get_number): get_number = str(get_number).replace(",", ".")

		try:
			float(get_number)
			return True
		except ValueError:
			return False


def format_rate(amount: Union[float, int], around: int = 2) -> str:
	'''Преобразование числа в читаемый вид (123456789 -> 123 456 789)'''
	if "," in str(amount): amount = float(str(amount).replace(",", "."))
	if " " in str(amount): amount = float(str(amount).replace(" ", ""))
	amount = str(round(amount, around))

	out_amount, save_remains = [], ""

	if "." in amount: save_remains = amount.split(".")[1]
	save_amount = [char for char in str(int(float(amount)))]

	if len(save_amount) % 3 != 0:
		if (len(save_amount) - 1) % 3 == 0:
			out_amount.extend([save_amount[0]])
			save_amount.pop(0)
		elif (len(save_amount) - 2) % 3 == 0:
			out_amount.extend([save_amount[0], save_amount[1]])
			save_amount.pop(1)
			save_amount.pop(0)
		else:
			print("Error 4388326")

	for x, char in enumerate(save_amount):
		if x % 3 == 0: out_amount.append(" ")
		out_amount.append(char)

	response = "".join(out_amount).strip() + "." + save_remains

	if response.endswith("."):
		response = response[:-1]

	return response
