from src.agents.vector_db import splitter, db
from langchain.agents import create_agent
from langchain_groq import ChatGroq
import os

RAG_AGENT_KEY = os.environ['RAG_AGENT_KEY']


def retreive_data(query):
    docs = db.similarity_search(
        query, k=4
    )
    context = "\n".join(doc.page_content for doc in docs)
    return context


def ask_llm(question, context):
    prompt = f"""
        You are an AI research assistant.

        Answer ONLY using the following context.

        Context:

        {context}

        Question:

        {question}
        """
    agent = create_agent(
        model=ChatGroq(
            model="llama-3.3-70b-versatile",
            api_key=RAG_AGENT_KEY,
            temperature=0,
        ),
    )
    response = agent.invoke({"messages": prompt})
    return response['messages'][-1].content