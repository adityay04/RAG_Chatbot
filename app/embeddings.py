import os
from dotenv import load_dotenv

from langchain_google_genai import GoogleGenerativeAIEmbeddings
from chunker import split_transcript
from ingest import get_transcript


load_dotenv()


def create_embedding_model():
    return GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-2",
        output_dimensionality=768,
        google_api_key=os.getenv("GEMINI_API_KEY"),
    )


if __name__ == "__main__":
    url = input("Enter YouTube URL: ")

    transcript = get_transcript(url)

    chunks = split_transcript(transcript)

    print(f"\nTranscript length: {len(transcript)}")
    print(f"Number of chunks: {len(chunks)}")

    embeddings = create_embedding_model()

    vectors = embeddings.embed_documents(chunks)

    print(f"\nNumber of vectors: {len(vectors)}")
    print(f"Vector dimensions: {len(vectors[0])}")

    print("\nFirst 10 values of first vector:")
    print(vectors[0][:10])