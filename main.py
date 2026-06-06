import asyncio
import aiohttp
from datetime import datetime, timedelta

async def main():
    dates = [(datetime.now() - timedelta(days=i)).strftime('%d.%m.%Y') for i in range(10)]
    result = []

    async with aiohttp.ClientSession() as session:
        for date in dates:
            url = f'https://api.privatbank.ua/p24api/exchange_rates?json&date={date}'

            try:

                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        currency = {}

                        for el in data['exchangeRate']:
                            if el['currency'] in ('USD', 'EUR'):
                                currency[el['currency']] = {
                                    'sale': el.get('saleRate'),
                                    'purchase': el.get('purchaseRate')
                                }

                        result.append({date: currency})
                    else:
                        print(f'Error status: {response.status} for {url}')

            except aiohttp.ClientConnectorError as error:
                print(f'Connection error: {url}', str(error))


    for item in result:
        print(item)


if __name__ == '__main__':
    asyncio.run(main())