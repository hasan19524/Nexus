import httpx
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("ZAI_API_KEY")
BASE_URL = os.getenv("ZAI_BASE_URL")
MODEL = os.getenv("ZAI_MODEL")


async def test():
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": "Hello"}],
        "stream": False,
    }

    print(f"Sending raw request to {BASE_URL}/chat/completions...")
    print(f"Using Model: {MODEL}")
    print(f"Using Key: {API_KEY[:10]}...{API_KEY[-4:]}")

    async with httpx.AsyncClient(timeout=30.0) as client:
        res = await client.post(
            f"{BASE_URL}/chat/completions", headers=headers, json=payload
        )

        print(f"\nStatus Code: {res.status_code}")
        print(f"Raw Response Body: \n{res.text}")


asyncio.run(test())
