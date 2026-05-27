import asyncio
import aiohttp
import json
from data.config import ADMIN, TOKEN, db
from aiogram import Bot
from aiogram.client.session.aiohttp import AiohttpSession
from loguru import logger



session = AiohttpSession()
bot_settings = {"session": session, "parse_mode": "HTML"}
bot = Bot(token=TOKEN, **bot_settings)




async def fetch_coinbase_rate(cur1: str, cur2: str):
	async with aiohttp.ClientSession() as session:
		async with session.get(f'https://api.coinbase.com/v2/exchange-rates?currency={cur1.upper()}') as resp:
			if resp.status == 200:
				data = await resp.json()
				try:
					return float(data['data']['rates'][cur2.upper()])
				except KeyError:
					raise ValueError(f"Rate for {cur2.upper()} not found in Coinbase response")
			else:
				raise aiohttp.ClientResponseError(resp.request_info, resp.history, code=resp.status, message=f"Coinbase API request failed with status code {resp.status}")


async def send_error_notification(text: str, admins_db: list, settings: dict):
	try:
		await bot.send_message(settings['chat_id'], text, message_thread_id=settings['notification_message_thread_id'])
	except Exception as e:
		logger.exception(f"Error sending notification to main chat: {e}")
		for admin in admins_db:
			try:
				await bot.send_message(admin['user_id'], text, message_thread_id=settings['notification_message_thread_id'])
			except Exception as e:
				logger.exception(f"Error sending notification to admin {admin['user_id']}: {e}")
		for admin_id in ADMIN:
			try:
				await bot.send_message(admin_id, text, message_thread_id=settings['notification_message_thread_id'])
			except Exception as e:
				logger.exception(f"Error sending notification to admin {admin_id}: {e}")


async def checkCourse():
	logger.info('Курс чекается')
	
	while True:
		await db.setup()
		pars = await db.get_all_coins()

		logger.info(pars)

		for coin in pars:
			
			try:
				
				short_name_first = coin['coin_name']
				short_name_last = 'RUB'

				courseReal = await fetch_coinbase_rate(short_name_first.upper(), short_name_last.upper())
			
				await db.update_course(coin['coin_name'], courseReal)
										
			except KeyError as e:
				logger.exception(e)
				
			except (aiohttp.ClientResponseError, json.JSONDecodeError, ValueError) as e:
				text = f'''
<b>❗️ Внимание ❗️</b>

Не удалось спасти курс для пары <code>{coin['coin_name']}</code>.
Ошибка: {e}
'''
				#await send_error_notification(text, admins_db, settings)
			except Exception as e:
				logger.exception(e)

		await asyncio.sleep(120)  # Курс чекается каждые 5 минут

	
asyncio.run(checkCourse())