from mexc_api.spot import Spot
from mexc_api.common.enums import Side, OrderType
from loguru import logger
from data.config import MEXC_KEY, MEXC_SECRET

spot = Spot(MEXC_KEY, MEXC_SECRET)



async def checkBalanceMEXC():
    account = spot.account.get_account_info()
    logger.info(account)

    try:
        return account['balances']
    
    except Exception as e:
        logger.exception(e)
        return False


async def buyCryptoMexc(symbol: str, amount: str) -> bool:
    """
    This function is used to place a buy order on the MEXC exchange for a specified cryptocurrency symbol and amount.

    Parameters:
    - symbol (str): The symbol of the cryptocurrency to buy.
    - amount (str): The amount of the cryptocurrency to buy.

    Returns:
    - bool: True if the buy order is successfully placed, False otherwise.

    Example:
    >>> buyCryptoMexc('BTC', '0.01')
    True
    """

    match symbol:
        case 'LTC':
            para = 'LTCUSDT'
            amount = str(round(float(amount), 3))
        case 'BTC':
            para = 'BTCUSDC'
            amount = str(round(float(amount), 5))

    
    try:
        spot.account.new_order(
            para,
            Side.BUY,
            OrderType.MARKET,
            amount
        )
        return True
    
    except Exception as e:
        logger.exception(e)
        return False