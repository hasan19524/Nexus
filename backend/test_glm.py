import asyncio
from ai.client import ai_client


async def main():
    print("Initializing AIClient...")

    messages = [
        {"role": "system", "content": "You are Nexus, a helpful AI assistant."},
        {"role": "user", "content": "Hello Nexus."},
    ]

    print(f"Active Provider: {ai_client.provider.get_provider_name()}")
    print("Sending request...")

    response = await ai_client.generate_text(messages)

    print("\n=== RESPONSE ===")
    print(f"Text: {response.text}")
    print(f"Provider: {response.provider}")
    print(f"Model: {response.model}")
    print(f"Latency: {response.latency:.2f}s")
    print(f"Tokens In: {response.tokens_in}")
    print(f"Tokens Out: {response.tokens_out}")
    print(f"Cost: ${response.estimated_cost:.6f}")
    print("===============")


asyncio.run(main())
