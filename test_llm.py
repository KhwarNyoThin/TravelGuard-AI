import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL")
)

response = llm.invoke(
    "Suggest five tourist attractions in Bangkok."
)

print(response.content)