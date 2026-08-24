"""Embedder híbrido: Hugging Face (online) ou ONNX local (offline)."""
import requests
import chromadb
from chromadb.utils import embedding_functions
from src.core.config import settings


class Embedder:
    def __init__(self, model_name: str = None):
        self.model_name = model_name or settings.EMBEDDING_MODEL
        self.mode = settings.EMBEDDING_MODE  # "auto", "online" ou "offline"

        # Backend online
        self.api_url = f"https://api-inference.huggingface.co/pipeline/feature-extraction/{self.model_name}"
        self.headers = {}
        if settings.HF_TOKEN:
            self.headers["Authorization"] = f"Bearer {settings.HF_TOKEN}"

        # Backend offline
        self._local_ef = None

    @property
    def local_ef(self):
        """Singleton do embedding function local (ONNX)."""
        if self._local_ef is None:
            self._local_ef = embedding_functions.DefaultEmbeddingFunction()
        return self._local_ef

    def _embed_online(self, texts: list[str]) -> list[list[float]]:
        """Usa API do Hugging Face."""
        payload = {"inputs": texts}
        response = requests.post(
            self.api_url,
            headers=self.headers,
            json=payload,
            timeout=10  # segundos
        )
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and all(isinstance(r, list) for r in result):
                return result
            return [result]
        else:
            raise RuntimeError(f"HF API error {response.status_code}: {response.text}")

    def _embed_offline(self, texts: list[str]) -> list[list[float]]:
        """Usa modelo ONNX local (ChromaDB)."""
        return self.local_ef(texts)

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Retorna embeddings, com fallback automático."""
        if isinstance(texts, str):
            texts = [texts]

        if self.mode == "offline":
            return self._embed_offline(texts)

        if self.mode == "online":
            return self._embed_online(texts)

        # modo "auto": tenta online, fallback offline
        try:
            return self._embed_online(texts)
        except Exception as e:
            print(f"⚠️  Embedding online falhou ({e}). Usando modelo local.")
            return self._embed_offline(texts)

    def embed_query(self, text: str) -> list[float]:
        """Embedding de uma única consulta."""
        return self.embed([text])[0]