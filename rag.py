import numpy as np
from sentence_transformers import SentenceTransformer
from gigachat import GigaChat


class SimpleRAG:
    def __init__(self, gigachat_token: str):
        self.client = GigaChat(credentials=gigachat_token, verify_ssl_certs=False)
        self.encoder = SentenceTransformer("all-MiniLM-L6-v2")
        self.documents = []
        self.embeddings = None

    def add_documents(self, documents: list[str], ids: list[str] = None):
        self.documents = documents
        self.embeddings = self.encoder.encode(documents)

    def query(self, question: str, n_results: int = 3) -> str:
        context = ""
        if self.documents:
            question_embedding = self.encoder.encode([question])[0]
            similarities = np.dot(self.embeddings, question_embedding)
            top_indices = np.argsort(similarities)[-n_results:][::-1]
            context = "\n\n".join([self.documents[i] for i in top_indices])

        if context:
            prompt = f"""Use the following context to answer the question. If the context doesn't contain relevant information, say so.

Context:
{context}

Question: {question}

Answer:"""
        else:
            prompt = f"Question: {question}\n\nAnswer:"

        response = self.client.chat(prompt)

        return response.choices[0].message.content
