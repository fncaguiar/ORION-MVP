"""Gerenciamento da base vetorial com ChromaDB (embedding via Embedder)."""
import uuid
import chromadb
from chromadb.config import Settings as ChromaSettings
from src.core.config import settings
from src.memory.embedder import Embedder


class VectorStore:
    def __init__(self, collection_name: str = "orion_memory"):
        self.client = chromadb.PersistentClient(
            path=settings.CHROMA_PERSIST_DIR,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self.embedder = Embedder()
        # Não usamos embedding_function da collection; calculamos embeddings manualmente
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def add(self, texts: list[str], metadatas: list[dict] = None, ids: list[str] = None):
        """Adiciona documentos à coleção."""
        if ids is None:
            ids = [str(uuid.uuid4()) for _ in texts]
        embeddings = self.embedder.embed(texts)
        self.collection.add(
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
            ids=ids,
        )

    def search(self, query: str, k: int = 5) -> list[dict]:
        """Busca os documentos mais relevantes."""
        query_embedding = self.embedder.embed_query(query)
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=k,
            include=["documents", "metadatas", "distances"],
        )
        out = []
        if results["ids"][0]:
            for i in range(len(results["ids"][0])):
                out.append({
                    "id": results["ids"][0][i],
                    "document": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i] if results["metadatas"][0] else {},
                    "distance": results["distances"][0][i],
                })
        return out

    def count(self) -> int:
        return self.collection.count()