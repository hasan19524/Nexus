import uuid
from core.retrieval.vector_db import vector_db
from core.retrieval.chunker import chunk_text
from core.retrieval.metadata import metadata_generator
from core.retrieval.collection_selector import collection_selector
from core.retrieval.ranker import ranker
from schemas.context import ContextObject


class RetrievalEngine:
    """The core orchestrator for the AI Context Operating System."""

    async def ingest(
        self, text: str, collection_name: str, source_type: str = "user_explicit"
    ):
        """
        WRITE PATH: Ingests raw text into the vector database.
        """
        print(f"[Retrieval Engine] Ingesting data into '{collection_name}'...")
        chunks = chunk_text(text)
        collection = vector_db.get_or_create_collection(collection_name)

        for chunk in chunks:
            meta = await metadata_generator.generate(chunk)
            meta["source_type"] = source_type
            chunk_id = str(uuid.uuid4())

            collection.add(documents=[chunk], metadatas=[meta], ids=[chunk_id])

        print(f"[Retrieval Engine] Successfully ingested {len(chunks)} chunk(s).")

    async def search(self, prompt: str, top_k: int = 4, collections: list[str] = None) -> list[ContextObject]:
        """
        READ PATH: Retrieves relevant context from the vector database.
        If 'collections' is provided, use them. Otherwise, use the CollectionSelector.
        """
        print(f"[Retrieval Engine] Searching for: '{prompt}'")

        # 1. Select collections
        if collections:
            collections_to_search = collections
        else:
            collections_to_search = collection_selector.select(prompt)
        all_results = []

        for col_name in collections_to_search:
            try:
                collection = vector_db.get_or_create_collection(col_name)
                # Query ChromaDB
                results = collection.query(query_texts=[prompt], n_results=top_k)

                # Parse ChromaDB results into ContextObjects
                if results and results["documents"]:
                    for i, doc in enumerate(results["documents"][0]):
                        meta = (
                            results["metadatas"][0][i] if results["metadatas"] else {}
                        )
                        dist = (
                            results["distances"][0][i] if results["distances"] else 0.0
                        )

                        # ChromaDB cosine distance: lower = better. We want score: higher = better.
                        score = 1.0 - dist

                        ctx_obj = ContextObject(
                            id=results["ids"][0][i],
                            content=doc,
                            collection=col_name,
                            metadata=meta,
                            score=score,
                        )
                        all_results.append(ctx_obj)
            except Exception as e:
                print(f"[Retrieval Engine] Error searching {col_name}: {e}")

        # 2. Rank results
        ranked_results = ranker.rank(all_results, top_k)

        print(
            f"[Retrieval Engine] Found {len(ranked_results)} relevant context chunks."
        )
        return ranked_results


retrieval_engine = RetrievalEngine()
