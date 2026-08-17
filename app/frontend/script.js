const API_URL = "http://127.0.0.1:8000";
const youtubeInput = document.getElementById("youtube-url");

const loadVideoButton = document.getElementById("load-video");

const videoContainer = document.getElementById("video-container");

const youtubePlayer = document.getElementById("youtube-player");

const questionInput = document.getElementById("question-input");

const sendButton = document.getElementById("send-button");

const chatMessages = document.getElementById("chat-messages");
function extractYouTubeId(url) {
  try {
    const parsedUrl = new URL(url);
    if (parsedUrl.hostname.includes("youtube.com")) {
      return parsedUrl.searchParams.get("v");
    }
    if (parsedUrl.hostname.includes("youtu.be")) {
      return parsedUrl.pathname.substring(1);
    }
  } catch (error) {
    console.error("Invalid YouTube URL");
  }

  return null;
}

loadVideoButton.addEventListener("click", () => {
  const url = youtubeInput.value.trim();

  const videoId = extractYouTubeId(url);

  if (!videoId) {
    alert("Please enter a valid YouTube URL.");

    return;
  }

  youtubePlayer.src = `https://www.youtube.com/embed/${videoId}`;

  videoContainer.classList.remove("hidden");
});
function addMessage(message, sender) {
  const messageElement = document.createElement("div");

  messageElement.classList.add("message");

  if (sender === "user") {
    messageElement.classList.add("user-message");
  } else {
    messageElement.classList.add("bot-message");
  }

  const avatar = document.createElement("div");

  avatar.classList.add("avatar");

  avatar.textContent = sender === "user" ? "YOU" : "AI";

  const content = document.createElement("div");

  content.classList.add("message-content");

  const paragraph = document.createElement("p");

  paragraph.textContent = message;

  content.appendChild(paragraph);

  messageElement.appendChild(avatar);

  messageElement.appendChild(content);

  chatMessages.appendChild(messageElement);

  chatMessages.scrollTop = chatMessages.scrollHeight;
}
async function askQuestion() {
  const question = questionInput.value.trim();

  if (!question) {
    return;
  }
  addMessage(question, "user");

  questionInput.value = "";

  sendButton.disabled = true;

  sendButton.textContent = "...";

  try {
    const response = await fetch(`${API_URL}/ask`, {
      method: "POST",

      headers: {
        "Content-Type": "application/json",
      },

      body: JSON.stringify({
        question: question,
      }),
    });

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    const data = await response.json();
    addMessage(data.answer, "bot");
  } catch (error) {
    console.error(error);

    addMessage("Something went wrong while contacting the RAG API.", "bot");
  } finally {
    sendButton.disabled = false;

    sendButton.textContent = "Send";
  }
}

sendButton.addEventListener("click", askQuestion);

questionInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter") {
    askQuestion();
  }
});
