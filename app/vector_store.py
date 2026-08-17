import os
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from chunker import split_transcript
from ingest import get_transcript
load_dotenv()

def create_embedding_model():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY not found. "
            "Make sure your .env file exists in the project root."
        )

    return GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-2",
        output_dimensionality=768,
        google_api_key=api_key,
    )


def create_vector_store():
    embeddings = create_embedding_model()

    vector_store = Chroma(
        collection_name="youtube_rag",
        embedding_function=embeddings,
        persist_directory="../data/chroma",
    )

    return vector_store


if __name__ == "__main__":
    url = input("Enter YouTube URL: ")

    transcript = get_transcript(url)

    print(f"\nTranscript length: {len(transcript)}")

    chunks = split_transcript(transcript)

    print(f"Number of chunks: {len(chunks)}")

    documents = []

    for i, chunk in enumerate(chunks):
        document = Document(
            page_content=chunk,
            metadata={
                "source": url,
                "chunk_id": i,
            },
        )

        documents.append(document)

    vector_store = create_vector_store()

    ids = [
        f"chunk-{i}"
        for i in range(len(documents))
    ]

    vector_store.add_documents(
        documents=documents,
        ids=ids,
    )

    print(f"\nStored {len(documents)} chunks in Chroma.")

    query = input("\nAsk something about the video: ")

    results = vector_store.similarity_search_with_score(
        query,
        k=3,
    )

    print("\nTOP 3 RESULTS")

    for rank, (document, score) in enumerate(results, start=1):
        print(f"\n--- Result {rank} ---")
        print(f"Distance: {score}")
        print(f"Chunk ID: {document.metadata['chunk_id']}")
        print("\nContent:")
        print(document.page_content)