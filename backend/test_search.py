import asyncio
from core.retrieval.engine import retrieval_engine


async def main():
    # Simulate a user prompt
    prompt = "What framework does Hasan prefer for the backend?"

    print(f"Searching for: {prompt}...")
    results = await retrieval_engine.search(prompt, top_k=2)

    print("\n--- SEARCH RESULTS ---")
    for res in results:
        print(f"Score: {res.score:.4f} | Collection: {res.collection}")
        print(f"Content: {res.content}")
        print(f"Metadata: {res.metadata}")
        print("-" * 40)


asyncio.run(main())
