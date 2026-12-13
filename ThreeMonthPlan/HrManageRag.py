from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate

model = ChatOllama(
    model = "qwen3:0.6b",
    temperature = 0,
)

embeddings = OllamaEmbeddings(model="nomic-embed-text:latest")

loader = TextLoader("hr_policy.txt", encoding="utf-8")

documents = loader.load()

print("Loaded document:", documents)

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=150,
    chunk_overlap=20
)

chunks = text_splitter.split_documents(documents)

print(f"Total chunks created: {len(chunks)}")

vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings
)

print("Vector database created successfully!")

# ---------------------------------
# 5. CREATE RETRIEVER
# ---------------------------------

retriever = vectorstore.as_retriever(
    search_kwargs={"k": 3}
)

question = "How many maximum leaves can be carried forward to the next year?"

retrieved_docs = retriever.invoke(question)

# Combine retrieved content
context = "\n\n".join(
    doc.page_content for doc in retrieved_docs
)

print("Retrieved documents:", context)

prompt = ChatPromptTemplate.from_template("""
You are a helpful AI assistant.

Answer the question using ONLY the
provided context.

If the answer is not available in the
context, say:
"I don't know based on the provided documents."

Context:
{context}

Question:
{question}

Answer:
""")

answer = model.invoke(
    prompt.format_prompt(
        context=context,
        question=question
    ).to_messages()
)

print("Answer:", answer.content)


