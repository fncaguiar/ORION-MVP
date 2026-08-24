"""Memória de longo prazo: salva conversas e fatos no Chroma."""
from src.memory.vector_store import VectorStore


class LongTermMemory:
    def __init__(self):
        self.store = VectorStore(collection_name="conversations")

    async def store_interaction(self, user_msg: str, assistant_msg: str, metadata: dict = None):
        """Armazena uma troca de mensagens."""
        text = f"Usuário: {user_msg}\nAssistente: {assistant_msg}"
        meta = metadata or {}
        meta["type"] = "conversation"
        self.store.add(texts=[text], metadatas=[meta])

    async def retrieve_context(self, query: str, k: int = 3) -> str:
        """Recupera trechos relevantes de conversas anteriores."""
        results = self.store.search(query, k=k)
        if not results:
            return ""
        return "\n---\n".join([r["document"] for r in reversed(results)])

    async def store_fact(self, fact: str):
        """Armazena um fato isolado (ex: preferência do usuário)."""
        self.store.add(
            texts=[fact],
            metadatas=[{"type": "fact"}]
        )

    async def search_facts(self, query: str, k: int = 3) -> list[str]:
        results = self.store.search(query, k=k)
        return [r["document"] for r in results if r["metadata"].get("type") == "fact"]