import os

from dotenv import load_dotenv

from langchain_chroma import Chroma
from langchain_google_genai import (
    GoogleGenerativeAIEmbeddings,
    ChatGoogleGenerativeAI,
)
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

COLLECTION_NAME = "youtube_rag"
PERSIST_DIRECTORY = "../data/chroma"

MAX_DISTANCE = 0.75

def create_embedding_model():

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY not found. "
            "Check your .env file."
        )

    return GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-2",
        output_dimensionality=768,
        google_api_key=api_key,
    )

def create_vector_store():

    embeddings = create_embedding_model()

    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=PERSIST_DIRECTORY,
    )

def create_llm():

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY not found. "
            "Check your .env file."
        )

    return ChatGoogleGenerativeAI(
        model="gemini-3.6-flash",
        google_api_key=api_key,
    )

def retrieve_documents(question):

    vector_store = create_vector_store()

    results = vector_store.similarity_search_with_score(
        question,
        k=3,
    )

    filtered_results = [
        (document, score)
        for document, score in results
        if score <= MAX_DISTANCE
    ]

    return filtered_results

def format_documents(documents):

    formatted_documents = []

    for document in documents:

        chunk_id = document.metadata.get(
            "chunk_id",
            "unknown"
        )

        formatted_documents.append(
            f"[Chunk {chunk_id}]\n"
            f"{document.page_content}"
        )

    return "\n\n".join(
        formatted_documents
    )

def rewrite_question(
    question,
    chat_history
):
    if not chat_history:
        return question

    history_text = "\n".join(
        [
            f"{message['role']}: "
            f"{message['content']}"
            for message in chat_history
        ]
    )

    prompt = f"""
You are a question rewriting assistant.

Your job is to convert the user's latest
question into a standalone question.

Use the conversation history to understand
what the user is referring to.

Conversation history:
--------------------
{history_text}
--------------------

Latest question:
{question}

Return ONLY the rewritten question.

Do not answer the question.
"""

    llm = create_llm()

    response = llm.invoke(prompt)

    return response.text.strip()

def answer_question(
    question,
    chat_history
):

    search_question = rewrite_question(
        question,
        chat_history
    )

    print(
        f"\nSearch query: {search_question}"
    )

    results = retrieve_documents(
        search_question
    )

    print(
        "\nRETRIEVED DOCUMENTS"
    )

    print(
        f"\nRetrieved {len(results)} "
        f"relevant chunks."
    )

    if not results:

        print(
            "\nNo documents passed the "
            "relevance threshold."
        )

        return (
            "I couldn't find that information "
            "in the video."
        )

    for rank, (document, score) in enumerate(
        results,
        start=1
    ):

        chunk_id = document.metadata.get(
            "chunk_id",
            "unknown"
        )

        print(
            f"\n Result {rank}"
        )

        print(
            f"Distance: {score:.4f}"
        )

        print(
            f"Chunk ID: {chunk_id}"
        )

        print("\nContent:")

        print(
            document.page_content
        )

    documents = [
        document
        for document, score in results
    ]

    context = format_documents(
        documents
    )

    history_text = "\n".join(
        [
            f"{message['role']}: "
            f"{message['content']}"
            for message in chat_history
        ]
    )

    prompt = ChatPromptTemplate.from_template(
        """
You are a YouTube video assistant.

Answer the user's question using ONLY
the transcript context provided below.

Conversation history is provided only to
help understand references and follow-up
questions.

Rules:

1. Use only information from the transcript.
2. Do not use outside knowledge.
3. Do not invent facts.
4. If the answer cannot be found in the
   transcript context, say:

   "I couldn't find that information
   in the video."

5. Keep the answer concise but informative.
6. At the end, provide the chunk IDs that
   support your answer.

Conversation history:
--------------------
{history}
--------------------

Transcript context:
--------------------
{context}
--------------------

Current question:
{question}

Answer:
"""
    )

    messages = prompt.format_messages(
        history=history_text,
        context=context,
        question=question,
    )

    llm = create_llm()

    response = llm.invoke(
        messages
    )

    return response.text


if __name__ == "__main__":
    print(
        "\nAsk questions about the video."
    )

    print(
        "Type 'exit' to quit."
    )

    chat_history = []

    while True:

        question = input(
            "\nYou: "
        ).strip()

        if not question:
            continue

        if question.lower() == "exit":

            print(
                "\nGoodbye!"
            )

            break

        answer = answer_question(
            question,
            chat_history
        )

        print(
            "\n===== FINAL ANSWER =====\n"
        )

        print(
            answer
        )

        chat_history.append(
            {
                "role": "user",
                "content": question,
            }
        )

        chat_history.append(
            {
                "role": "assistant",
                "content": answer,
            }
        )