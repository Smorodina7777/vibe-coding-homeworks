"""Run a single paid model check without connecting to VK."""
import asyncio
import os

import aiohttp

from bot import MODES, ask


async def main():
    key = os.environ.get('PROXYAPI_KEY')
    if not key:
        raise SystemExit('PROXYAPI_KEY is missing')
    mode = next(iter(MODES))
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30)) as session:
        result = await ask(session, key, 'openai/gpt-4o-mini', mode, [],
                           'Коротко предложи название для учебного каталога.')
    print(f'{mode}: {result}')


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except (aiohttp.ClientError, TimeoutError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f'Проверка не прошла: {type(error).__name__}') from None
