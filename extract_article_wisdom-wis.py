#!/usr/bin/env python3

import sys
from langchain_ollama import OllamaLLM, OllamaEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain.prompts import PromptTemplate
from langchain_community.vectorstores import DocArrayInMemorySearch
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

if len(sys.argv) < 4:
    print("Usage: extract_article_wisdom.py <pdf_path> <llm_model> <query>")
    sys.exit(1)

pdf_path = sys.argv[1]
llm_model = sys.argv[2]
user_query = sys.argv[3]

# Load models
llm = OllamaLLM(model=llm_model)
embeddings = OllamaEmbeddings(model='nomic-embed-text')

# Load and embed document
loader = PyPDFLoader(pdf_path)
pages = loader.load_and_split()
store = DocArrayInMemorySearch.from_documents(pages, embedding=embeddings)
retriever = store.as_retriever()

# Shared formatting
def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

# === Query-specific response ===
docs_for_query = retriever.get_relevant_documents(user_query)
context_query = format_docs(docs_for_query)

query_prompt = PromptTemplate.from_template("""
Use the following context to answer the user's question.

Context:
{context}

Question: {question}
""")
query_chain = (
    query_prompt
    | llm
    | StrOutputParser()
)

query_result = query_chain.invoke({
    "context": context_query,
    "question": user_query
})

# === Key Insight summary ===
insight_docs = retriever.get_relevant_documents("Summarize the main points of this article.")
context_insight = format_docs(insight_docs)

insight_prompt = PromptTemplate.from_template("""
Summarize the most important insights, arguments, and takeaways from the following document content.

Context:
{context}
""")
insight_chain = (
    insight_prompt
    | llm
    | StrOutputParser()
)

insight_result = insight_chain.invoke({
    "context": context_insight
})

# === Combined Output ===
final_output = f"""🧠 **Answer to your query:**\n{query_result}\n\n📌 **Key Insights:**\n{insight_result}"""
print(final_output)

