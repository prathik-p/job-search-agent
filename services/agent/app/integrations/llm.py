"""Model clients."""
from llama_index.embeddings.openai import OpenAIEmbedding

from app.config import get_settings


def get_embedder() -> OpenAIEmbedding:
    settings = get_settings()
    return OpenAIEmbedding(model=settings.embedding_model, api_key=settings.llm_api_key)