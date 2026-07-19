import httpx
import chromadb
from chromadb import EmbeddingFunction, Documents, Embeddings
from config.settings import settings


class OllamaEmbeddingFunction(EmbeddingFunction):
    """Custom embedding function to use local Ollama instead of OpenAI."""

    def __call__(self, input: Documents) -> Embeddings:
        embeddings = []
        # Using sync httpx because ChromaDB's internal API expects sync execution
        with httpx.Client(timeout=30.0) as client:
            for text in input:
                response = client.post(
                    f"{settings.ollama_base_url}/api/embeddings",
                    json={"model": settings.embedding_model, "prompt": text},
                )
                response.raise_for_status()
                embeddings.append(response.json()["embedding"])
        return embeddings


class VectorDB:
    """The pure ChromaDB connection manager."""

    def __init__(self):
        self.client = chromadb.PersistentClient(path=settings.chroma_persist_dir)
        self.embedder = OllamaEmbeddingFunction()
        print("[Nexus Retrieval] ChromaDB initialized.")

    def get_or_create_collection(self, name: str):
        return self.client.get_or_create_collection(
            name=name,
            embedding_function=self.embedder,
            metadata={
                "hnsw:space": "cosine"
            },  # Use cosine similarity for semantic search
        )


vector_db = VectorDB()
