from langchain_text_splitters import RecursiveCharacterTextSplitter
from ingest import get_transcript


def split_transcript(text: str):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=100,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = splitter.split_text(text)

    return chunks


if __name__ == "__main__":
    url = input("Enter YouTube URL: ")

    transcript = get_transcript(url)

    chunks = split_transcript(transcript)

    print("\nOriginal transcript length:", len(transcript))
    print("Number of chunks:", len(chunks))

    print("\n--- FIRST CHUNK ---\n")
    print(chunks[0])

    print("\n--- SECOND CHUNK ---\n")
    print(chunks[1])

    print("\n--- THIRD CHUNK ---\n")
    print(chunks[2])