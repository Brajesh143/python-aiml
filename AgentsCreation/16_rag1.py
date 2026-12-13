from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_ollama import ChatOllama, OllamaEmbeddings

# ---------------------------------
# 1. LOAD DOCUMENT
# ---------------------------------

loader = TextLoader(
    "company.txt",
    encoding="utf-8"
)

documents = loader.load()

print("Documents loaded successfully!")


# ---------------------------------
# 2. SPLIT DOCUMENT INTO CHUNKS
# ---------------------------------

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=300,
    chunk_overlap=50
)

chunks = text_splitter.split_documents(documents)

print(f"Total chunks created: {len(chunks)}")


# ---------------------------------
# 3. CREATE EMBEDDINGS
# ---------------------------------

embeddings = OllamaEmbeddings(
    model="nomic-embed-text:latest"
)


# ---------------------------------
# 4. STORE IN FAISS VECTOR DATABASE
# ---------------------------------

vectorstore = FAISS.from_documents(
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


# ---------------------------------
# 6. INITIALIZE GEMINI LLM
# ---------------------------------

llm = ChatOllama(
    model="qwen3:1.7b",
    temperature=0
)


# ---------------------------------
# 7. CREATE PROMPT
# ---------------------------------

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


# ---------------------------------
# 8. RAG QUESTION ANSWERING
# ---------------------------------

def ask_question(question):

    # Retrieve relevant documents
    retrieved_docs = retriever.invoke(question)

    # Combine retrieved content
    context = "\n\n".join(
        doc.page_content for doc in retrieved_docs
    )

    # Generate answer using Gemini
    chain = prompt | llm | StrOutputParser()

    answer = chain.invoke({
        "context": context,
        "question": question
    })

    print("\nRetrieved Context:")
    print(context)

    print("\nAI Answer:")
    print(answer)


# ---------------------------------
# 9. USER INTERACTION
# ---------------------------------

while True:

    question = input("\nAsk a question (type exit to stop): ")

    if question.lower() == "exit":
        break

    ask_question(question)
