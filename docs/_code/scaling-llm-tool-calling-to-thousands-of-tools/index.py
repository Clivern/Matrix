import shutil

from langchain_chroma import Chroma
from langchain_core.embeddings import Embeddings
from sentence_transformers import SentenceTransformer

from catalog import TOOLS, tool_text


class TransformerEmbeddings(Embeddings):
    def __init__(self, model_name):
        self.model = SentenceTransformer(model_name)

    def embed_documents(self, texts):
        return self.model.encode(texts, normalize_embeddings=True).tolist()

    def embed_query(self, text):
        return self.model.encode(text, normalize_embeddings=True).tolist()


# Local transformer model, no API key. LangChain asks it for vectors, Chroma stores them.
embeddings = TransformerEmbeddings("sentence-transformers/all-MiniLM-L6-v2")

shutil.rmtree("./chroma_tools", ignore_errors=True)

store = Chroma(
    collection_name="tools",
    embedding_function=embeddings,
    persist_directory="./chroma_tools",
    collection_metadata={"hnsw:space": "cosine"},
)

store.add_texts(
    texts=[tool_text(t) for t in TOOLS],
    metadatas=[{"name": t["name"]} for t in TOOLS],
    ids=[t["name"] for t in TOOLS],
)


def search_tools(query, k=5):
    hits = store.similarity_search_with_score(query, k=k)
    return hits
