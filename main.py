import asyncio
import aiohttp
import sys
from datetime import datetime, timedelta

MAX_DAYS = 10

def parse_args() -> int:
    if len(sys.argv) != 2:
        print('INFO: You need to enter number of days')
        sys.exit(1)
    
    try:
        days = int(sys.argv[1])

    except ValueError:
        print('ERROR: Days must be an integer')
        sys.exit(1)
    
    if days < 1:
        print('ERROR: Number of days must be at least 1')
        sys.exit(1)
    
    if days > MAX_DAYS:
        print(f'ERROR: Number of days can not be more {MAX_DAYS} days')
        sys.exit(1)
    
    return days

def take_days(days: int) -> list[str]:

    return [(datetime.now() - timedelta(days= i + 1)).strftime('%d.%m.%Y') for i in range(days)]

async def fetch_rate(session: aiohttp.ClientSession, date: str) -> dict | None:
    URL = f'https://api.privatbank.ua/p24api/exchange_rates?json&date={date}'

    try:
        async with session.get(URL) as response:          
            if response.status == 200:
                data = await response.json()
                currency = {}

                for el in data['exchangeRate']:
                    if el['currency'] in ('USD', 'EUR'):
                        currency[el['currency']] = {
                            'sale': el.get('saleRate'),
                            'purchase': el.get('purchaseRate')
                        }
                
                return {date: currency}
            
    except aiohttp.ClientConnectorError as error:
        print(f'Connection error: {URL}', str(error))
        return None

async def fetch_rates(dates: list[str]) -> list[dict]:
    async with aiohttp.ClientSession() as session:
        tasks = [fetch_rate(session, date) for date in dates]

        result = await asyncio.gather(*tasks)
    
    return [el for el in result if el is not None]

async def main():
    days = parse_args()

    dates = take_days(days)

    result = await fetch_rates(dates)

    for item in result:
        print(item)


if __name__ == '__main__':
    asyncio.run(main())