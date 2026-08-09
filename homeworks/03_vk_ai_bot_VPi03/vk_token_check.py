import os
import asyncio
import aiohttp
from dotenv import load_dotenv

load_dotenv()
VK_TOKEN = os.getenv('VK_TOKEN')
DISABLE_SSL_VERIFY = os.getenv("DISABLE_SSL_VERIFY", "0") == "1"

if not VK_TOKEN:
    raise ValueError("VK_TOKEN must be set in .env")

async def check_vk_token(token: str):
    url = "https://api.vk.com/method/groups.getById"
    params = {
        "access_token": token,
        "v": "5.131",
    }
    timeout = aiohttp.ClientTimeout(total=30)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(
            url,
            params=params,
            ssl=False if DISABLE_SSL_VERIFY else None,
        ) as resp:
            data = await resp.json(content_type=None)
            if "error" in data:
                error = data["error"]
                raise RuntimeError(
                    f"VK API: {error.get('error_msg', 'неизвестная ошибка')} "
                    f"(код {error.get('error_code', '?')})"
                )
            else:
                response = data["response"]
                group = (
                    response["groups"][0]
                    if isinstance(response, dict)
                    else response[0]
                )
                print(
                    "VK-токен работает. "
                    f"Сообщество: {group['name']} (id{group['id']})"
                )


if __name__ == "__main__":
    asyncio.run(check_vk_token(VK_TOKEN))
