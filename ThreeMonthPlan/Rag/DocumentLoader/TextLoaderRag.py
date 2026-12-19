from langchain_community.document_loaders import PyPDFLoader, TextLoader


loader = TextLoader("RagDocuments/Policy.txt", encoding="utf8")

docs = loader.load()

print(f"Loaded {len(docs)} pages from the text document.")

print(docs[0].page_content)

print(docs[0].metadata)
