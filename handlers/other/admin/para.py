from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command
from aiogram.types import *

from utils.bot_database import BotDB
from utils.misc_func.bot_models import *

from keyboards.reply.adminkey import *
from keyboards.inline.adminkeyinline import *

from states.admin_state import *

from loader import *

from utils.misc_func.otherfunc import *



@adminRouter.callback_query(F.data=='backtomovecoins')
@adminRouter.message(F.text=='🪙 Пары крипты')
async def parsCrypto(upd: Union[Message, CallbackQuery], state: FSM):

	await state.clear()

	text = f'''
<b>🪙 Пары крипты</b>

Здесь Вы можете создать пары, для добавления монет воспользуйтесь соответствующей кнопкой
'''
	
	key = selectTypeCrypto

	try:
		return upd.message.edit_text(text, reply_markup=key)
	except:
		return upd.answer(text, reply_markup=key)
		


@adminRouter.callback_query(F.data=='movecoins')
async def movecoinsFunc(call: CallbackQuery, state: FSM):

	await state.clear()

	async with BotDB() as db:
		coins = await db.getAllCoins()

	text = f'''
В данном разделе Вы можете добавить новые монеты, удалить старые или отредактировать их

Всего монет: {len(coins)}
'''
	
	return call.message.edit_text(text, reply_markup=coinMoveKey)


@adminRouter.callback_query(F.data=='add_coin')
async def add_coinFunc(call: CallbackQuery, state: FSM):

	await state.clear()

	await state.set_state(addCoin.names)

	text = f'''
Введите в первой строке полное имя монеты (Например: USDT TRC20)
Во второй строке введте короткое имя монеты (Например: USDT)

Пример:
<code>USDT TRC20
USDT</code>
'''
	
	return call.message.edit_text(text, reply_markup=backFunKey('backtomovecoins'))


@adminRouter.message(addCoin.names)
async def addCoinNamse(msg: Message, state: FSM):

	try:
		if len(msg.text.split('\n')) == 2:
			
			await state.update_data(names = msg.text)
			await state.set_state(addCoin.procentage)

			return msg.answer('Введите процент комиссии для этой монеты\n\nПример:\n2', reply_markup=backFunKey('add_coin'))

		else:
			await state.set_state(addCoin.names)
			return msg.answer('Кажется, Вы ввели данные в неверном формате, попробуйте снова:', reply_markup=backFunKey('backtomovecoins'))

	except Exception as e:
		logger.error(e)
		await state.set_state(addCoin.names)
		return msg.answer('Кажется, Вы ввели данные в неверном формате, попробуйте снова:', reply_markup=backFunKey('backtomovecoins'))


@adminRouter.message(addCoin.procentage)
async def addCoinprocentage_Func(msg: Message, state: FSM):

	try:
		comission = float(msg.text)

		await state.update_data(procentage = comission)
		await state.set_state(addCoin.requisits)

		return msg.answer('Введите реквизиты для этой монеты:', reply_markup=backFunKey('add_coin'))

	except Exception as e:
		logger.error(e)
		await state.set_state(addCoin.procentage)
		return msg.answer('Кажется, Вы ввели данные в неверном формате, попробуйте снова:', reply_markup=backFunKey('add_coin'))


@adminRouter.message(addCoin.requisits)
async def addCoinrequisits_Func(msg: Message, state: FSM):

	requisits = msg.text

	data = await state.get_data()

	full_name, short_name = data.get('names').split('\n')

	comission = data.get('procentage')

	text = f'''
Название монеты: {full_name}
Короткое название: {short_name}
Процент комиссии: {comission}
Реквизиты получения: <code>{requisits}</code>

✅ Монета успешно добавлена
'''
	
	async with BotDB() as db:
		await db.addCoin(full_name, short_name, comission, requisits)

	return msg.answer(text, reply_markup=backFunKey('backtomovecoins'))







@adminRouter.callback_query(F.data=='delete_coin')
async def delete_coinFunc(call: CallbackQuery, state: FSM):

	await state.clear()

	async with BotDB() as db:
		coins = await db.getAllCoins()

	keyboard = coinListKey(coins, 'delcoin', 'movecoins', 4)

	return call.message.answer('Для удаления монеты нажмите на соответствующую кнопку\nИмейте ввиду, удаляя монету Вы удалите все пары, к которым была привязана данная монета', reply_markup=keyboard)


@adminRouter.callback_query(F.data=='req_list')
async def req_list_coinFunc(call: CallbackQuery, state: FSM):

	await state.clear()

	async with BotDB() as db:
		coins = await db.getAllCoins()

	keyboard = coinListKey(coins, 'setreq', 'movecoins', 4)

	return call.message.edit_text('Для смены реквизитов выберите моенту и затем введите новые реквизиты к ней', reply_markup=keyboard)



@adminRouter.callback_query(F.data=='proc_coin')
async def proc_coin_coinFunc(call: CallbackQuery, state: FSM):

	await state.clear()

	async with BotDB() as db:
		coins = await db.getAllCoins()

	keyboard = coinListKey(coins, 'setproc', 'movecoins', 4)

	return call.message.edit_text('Для смены процента выберите моенту и затем введите новый процент', reply_markup=keyboard)



@adminRouter.callback_query(F.data.startswith('setproc_'))
async def setprocFunc(call: CallbackQuery, state: FSM):

	await state.clear()

	await state.set_state(setProcent.coin_id)
	await state.update_data(coin_id = call.data.split('_')[1])
	await state.set_state(setProcent.procent)

	async with BotDB() as db:
		coin = await db.getCoin(call.data.split('_')[1])

	text = f"""
Процент сейчас: <code>{coin['procentage']}</code>

Отправьте новый процент <b>{coin['name']}</b>:
"""
	return call.message.edit_text(text, reply_markup=backFunKey('req_list'))

@adminRouter.message(setProcent.procent)
async def setProcentreqFunc(msg: Message, state: FSM):
	
	data = await state.get_data()

	try:
		procent = float(msg.text)

	except:
		await state.set_state(setProcent.procent)
		return msg.answer('Кажется, Вы ввели данные в неверном формате, попробуйте снова:', reply_markup=backFunKey('setproc_'))

	async with BotDB() as db:
		await db.updateProcent(data['coin_id'], procent)

	await state.clear()

	return msg.answer('✅ Процент успешно сменен', reply_markup=backFunKey('movecoins'))





@adminRouter.callback_query(F.data.startswith('setreq_'))
async def setreqFunc(call: CallbackQuery, state: FSM):

	await state.clear()

	await state.set_state(setRequisits.coin_id)
	await state.update_data(coin_id = call.data.split('_')[1])
	await state.set_state(setRequisits.req)

	async with BotDB() as db:
		coin = await db.getCoin(call.data.split('_')[1])

	text = f"""
Реквизиты сейчас: <code>{coin['requisits']}</code>

Отправьте новые реквизиты для <b>{coin['name']}</b>:
"""
	return call.message.edit_text(text, reply_markup=backFunKey('req_list'))

@adminRouter.message(setRequisits.req)
async def setRequisitsreqFunc(msg: Message, state: FSM):
	
	data = await state.get_data()

	async with BotDB() as db:
		await db.updateRequisits(data['coin_id'], msg.text)

	await state.clear()

	return msg.answer('✅ Реквизиты успешно сменен', reply_markup=backFunKey('movecoins'))



@adminRouter.callback_query(F.data.startswith('delcoin_'))
async def delCoinFunc(call: CallbackQuery, state: FSM):

	await state.clear()

	coin_id = call.data.split('_')[1]

	async with BotDB() as db:
		await db.deleteCoin(coin_id)
		coins = await db.getAllCoins()

	keyboard = coinListKey(coins, 'delcoin', 'movecoins', 4)

	return call.message.edit_reply_markup(reply_markup=keyboard)


@adminRouter.callback_query(F.data=='coinslist')
async def cryptoListViewFunc(call: CallbackQuery, state: FSM):

	await state.clear()

	async with BotDB() as db:
		coins = await db.getAllCoins()

	keyboard = coinListKey(coins, '_', 'movecoins', 4)

	return call.message.answer('Здесь представлен весь список имеющихся монет в боте', reply_markup=keyboard)

@adminRouter.callback_query(F.data=='opcr_crypto_crypto')
async def opcr_crypto_usdtFunc(call: CallbackQuery, state: FSM):

	await state.clear()

	async with BotDB() as db:
		pars = await db.getAllPars()

	text = f'''
Всего пар: {len(pars)}

Что бы просмотреть, какие пары есть у монеты нажмите на нее
'''
	async with BotDB() as db:
		coins = await db.getAllCoins()

	keyboard = coinListKey(coins, 'checkpar', 'backtomovecoins', 4)
	
	return call.message.edit_text(text, reply_markup=keyboard)


@adminRouter.callback_query(F.data.startswith('checkpar_'))
async def checkparFunc(call: CallbackQuery, state: FSM):

	await state.clear()

	uniq_id = call.data.split('_')[1]

	async with BotDB() as db:
		pars = await db.getAllParsCoin(uniq_id)
		coins = await db.getAllCoins()
		coinSelect = await db.getCoin(uniq_id)

	text = f"""
Вы выбрали монету: {coinSelect['name']}

Для того, что бы добавить пару для <b>{coinSelect['name']}</b> нажмите на соответсвующую монету снизу
"""

	list_pars = []
	logger.warning(pars)
	for i in coins:
		logger.info(i)
		if int(i['uniq_id']) == int(uniq_id):
			pass
		else:

			if i['uniq_id'] in [id_['id_last'] for id_ in pars]:
				
				list_pars.append({'name': i['name'], 'status': 1, 'uniq_id': i['uniq_id']})
			else:
				list_pars.append({'name': i['name'], 'status': 0, 'uniq_id': i['uniq_id']})


		# for item in pars:
		#     logger.warning(item)
		#     if i['uniq_id'] == item['id_first']:
		#         list_pars.append({'name': i['name'], 'status': 1, 'uniq_id': i['uniq_id']})
		#     else:
		#         list_pars.append({'name': i['name'], 'status': 0, 'uniq_id': i['uniq_id']})

	print(list_pars)

	if len(list_pars) <= 5:
		adjust = 2

	elif len(list_pars) > 5 < 10:
		adjust = 3

	else:
		adjust = 5



	return call.message.edit_text(text, reply_markup=coinListKeySelect(list_pars, 'opcr_crypto_crypto', adjust, uniq_id))

@adminRouter.callback_query(F.data.startswith('adp_'))
async def adpFunc(call: CallbackQuery, state: FSM):

	_, selID, id_ = call.data.split('_')

	print(selID, id_)

	async with BotDB() as db:
		coins = await db.getAllCoins()
		coinSelect1 = await db.getCoin(selID)
		coinSelect2 = await db.getCoin(id_)

	# await call.answer('Подождите, пробуем спарсить курс...', cache_time=1)

	testPars = get_binance_exchange_rate(f"{coinSelect1['short_name'].upper()}_{coinSelect2['short_name'].upper()}")

	if testPars == None:
		return call.answer('Такую пару не получится спарсить', True)

	logger.info(testPars)

	async with BotDB() as db:
		await db.addPair(int(selID), int(id_), float(testPars))
		pars = await db.getAllParsCoin(selID)



	list_pars = []
	logger.warning(pars)
	for i in coins:
		logger.info(i)
		if int(i['uniq_id']) == int(selID):
			pass
		else:

			if i['uniq_id'] in [id_['id_last'] for id_ in pars]:
				list_pars.append({'name': i['name'], 'status': 1, 'uniq_id': i['uniq_id']})
			else:
				list_pars.append({'name': i['name'], 'status': 0, 'uniq_id': i['uniq_id']})

	if len(list_pars) <= 5:
		adjust = 2

	elif len(list_pars) > 5 < 10:
		adjust = 3

	else:
		adjust = 5

	return call.message.edit_reply_markup(reply_markup=coinListKeySelect(list_pars, 'opcr_crypto_crypto', adjust, selID))

@adminRouter.callback_query(F.data.startswith('delp_'))
async def delpFunc(call: CallbackQuery, state: FSM):

	_, selID, id_ = call.data.split('_')

	print(selID, id_)

	async with BotDB() as db:
		await db.delPars(int(selID), int(id_))
		pars = await db.getAllParsCoin(selID)
		coins = await db.getAllCoins()

	list_pars = []
	logger.warning(pars)
	for i in coins:
		logger.info(i)
		if int(i['uniq_id']) == int(selID):
			pass
		else:

			if i['uniq_id'] in [id_['id_last'] for id_ in pars]:
				list_pars.append({'name': i['name'], 'status': 1, 'uniq_id': i['uniq_id']})
			else:
				list_pars.append({'name': i['name'], 'status': 0, 'uniq_id': i['uniq_id']})

	if len(list_pars) <= 5:
		adjust = 2

	elif len(list_pars) > 5 < 10:
		adjust = 3

	else:
		adjust = 5

	return call.message.edit_reply_markup(reply_markup=coinListKeySelect(list_pars, '_', adjust, selID))