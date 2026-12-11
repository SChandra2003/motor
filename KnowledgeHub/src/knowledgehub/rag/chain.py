from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

from knowledgehub.retrieval.dense import get_retriever
from knowledgehub.rag.prompts import rag_prompt


# Store conversation history separately for each session
sessions = {}


def generate_answer(question, session_id, access_level,source_type=None):

    # Step 1: Initialize Groq
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        temperature=0
    )

    # Step 2: Get conversation history
    history = sessions.get(session_id, [])

    # Step 3: Contextualize the question
    contextualize_prompt = ChatPromptTemplate.from_template(
        """
        Given the conversation history and latest question,
        rewrite the latest question as a standalone question.

        Do not answer the question.

        Conversation history:
        {history}

        Latest question:
        {question}
        """
    )

    contextualize_chain = contextualize_prompt | llm | StrOutputParser()

    if history:
        search_question = contextualize_chain.invoke({
            "history": history,
            "question": question
        })
    else:
        search_question = question

    # Step 4: Retrieve using contextualized question
    retriever = get_retriever(k=10, access_level=access_level, source_type=source_type)
    print("Original question:", question)
    print("Search question:", search_question)
    print("Session ID:", session_id)
    print("History:", history)
    documents = retriever.invoke(search_question)

    # Step 5: Format retrieved documents
    context = "\n\n".join(
        f"Source: {doc.metadata.get('source', 'Unknown')}\n"
        f"Content: {doc.page_content}"
        for doc in documents
    )

    # Step 6: Generate answer using original question
    chain = rag_prompt | llm | StrOutputParser()

    answer = chain.invoke({
        "history":history,
        "context": context,
        "question": question
    })

    # Step 7: Save conversation history
    sessions.setdefault(session_id, []).append({
        "question": question,
        "answer": answer
    })

    return {
        "answer": answer,
        "search_question": search_question,
        "sources": [
            {
                "content": doc.page_content,
                "metadata": doc.metadata
            }
            for doc in documents
        ]
    }