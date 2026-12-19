from langchain_community.document_loaders import PyPDFLoader

loader = PyPDFLoader("RagDocuments/hr_policy_manual_2023.pdf")

documents = loader.load()

print(f"Loaded {len(documents)} pages from the PDF document.")

print(documents[42].page_content)
print(documents[42].metadata)