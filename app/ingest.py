from youtube_transcript_api import YouTubeTranscriptApi

def get_video_id(url:str)->str:
    if "youtu.be/" in url:
        return url.split("youtu.be/")[1].split("?")[0]
    if "v=" in url:
        return url.split("v=")[1].split("&")[0]
    raise ValueError("Invalid YouTube URL")

def get_transcript(url: str) -> str:
    video_id = get_video_id(url)

    api = YouTubeTranscriptApi()

    transcript = api.fetch(video_id)

    text = " ".join(snippet.text for snippet in transcript)

    return text

if __name__ == "__main__":
    url = input("Enter YouTube URL: ")

    transcript = get_transcript(url)

    print("\nTranscript length:", len(transcript))
    print("\nFirst 1000 characters:\n")
    print(transcript[:1000])