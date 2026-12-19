from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import CharacterTextSplitter, RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings

loader = PyPDFLoader(file_path='ThreeMonthPlan/RagDocuments/hr_policy_manual_2023.pdf')

docs = loader.load()

print(len(docs))

splitter = CharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=0
)

chunks = splitter.split_documents(docs)

print(len(chunks))

embeddings = OllamaEmbeddings(model='nomic-embed-text:latest')

vector_store = FAISS.from_documents(chunks, embeddings)