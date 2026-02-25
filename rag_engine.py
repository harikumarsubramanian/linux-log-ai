from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.llms import Ollama

DB_PATH = "./chroma_db"

def create_vector_store(logs):

    texts = [
        f"{log['timestamp']} | {log['level']} | {log['host']} | {log['message']}"
        for log in logs
    ]

    embeddings = OllamaEmbeddings(model="nomic-embed-text")

    db = Chroma.from_texts(
        texts=texts,
        embedding=embeddings,
        persist_directory=DB_PATH
    )

    db.persist()

def query_logs(question):

    embeddings = OllamaEmbeddings(model="nomic-embed-text")
    db = Chroma(
        persist_directory=DB_PATH,
        embedding_function=embeddings
    )

    docs = db.similarity_search(question, k=5)

    context = "\n".join([doc.page_content for doc in docs])

    llm = Ollama(model="llama3")

    prompt = f"""
    You are a Linux log analysis expert.

    Based on the logs below:
    {context}

    Answer the question:
    {question}

    Provide root cause and troubleshooting steps.
    """

    return llm.invoke(prompt)
