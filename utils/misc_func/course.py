import aiohttp, asyncio
from loguru import logger

async def coinList_GARANTEX():
    async with aiohttp.ClientSession() as session:
        async with session.get('https://garantex.org/api/v2/markets') as resp:

            data = await resp.json()
            for i in data:
                print(i)
            

async def pairPrice_BINANCE(first_coin, last_coin):
    async with aiohttp.ClientSession() as sessionAIO:
        async with sessionAIO.get(f'https://api.binance.com/api/v3/ticker/price?symbol={first_coin}{last_coin}') as resp:
            data: dict = await resp.json()

    logger.info(data)
    if data.get('price') != None:
        return {'status': True, 'birge': 'binance', 'price': float(data.get('price')), 'reversed': False}
    
    else:        
        return {'status': False, 'birge': 'binance'}





# asyncio.run(pairPrice_BINANCE('RUB', 'BTC'))
# asyncio.run(coinList_GARANTEX())