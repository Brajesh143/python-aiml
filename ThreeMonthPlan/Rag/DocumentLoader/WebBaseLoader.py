from langchain_community.document_loaders import WebBaseLoader

loader = WebBaseLoader(web_path='https://www.geeksforgeeks.org/python-programming-language/')

docs = loader.load()

print(len(docs))

# print(docs)

print(docs[0].page_content)