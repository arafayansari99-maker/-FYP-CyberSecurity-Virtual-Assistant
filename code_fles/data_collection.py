import os
import sys
from langchain_community.document_loaders import TextLoader
from langchain_community.document_loaders import DirectoryLoader
from langchain.indexes import VectorstoreIndexCreator
from langchain_community.llms import OpenAI
from langchain_community.chat_models import ChatOpenAI

# Set OpenAI API key from environment variable
os.environ["OPENAI_API_KEY"] = os.getenv('OPENAI_API_KEY', '')

query = sys.argv[1] if len(sys.argv) > 1 else "What is this article about?"
loader = TextLoader('article_1.txt')
index = VectorstoreIndexCreator().from_loaders([loader])

print(index.query(query, llm=ChatOpenAI()))