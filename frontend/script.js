const API_URL = "http://127.0.0.1:8000/chat"; 
const chatButton = document.getElementById("chatbot-button");
const chatContainer = document.getElementById("chatbot-container");
const closeChat = document.getElementById("close-chat");
const chatForm = document.getElementById("chatbot-form");
const chatInput = document.getElementById("chatbot-input");
const chatMessages = document.getElementById("chatbot-messages");

let sessionId = "1762168726.0c1ebb48-84ed-55a4-8bde-1718c7399ab4";

let hasGreeted = false; // 👈 nuevo control

chatButton.addEventListener("click", () => {
chatContainer.classList.toggle("hidden");

  if (!hasGreeted && !chatContainer.classList.contains("hidden")) {
    setTimeout(() => {
      addMessage(
        "bot",
        "¡Hola! Soy el asistente del STO.<br>¿Sobre qué te gustaría hacer una consulta?"
      );
    }, 200);
    hasGreeted = true;
  }
});


closeChat.addEventListener("click", () => {
  chatContainer.classList.add("hidden");
});

chatForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const userMessage = chatInput.value.trim();
  if (!userMessage) return;

  addMessage("user", userMessage);
  chatInput.value = "";

  try {
    const response = await fetch(API_URL, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "session-id": sessionId,
        "browser-lang": "es"
      },
      body: JSON.stringify({
        chat: [{ role: "user", content: userMessage }]
      }),
    });

    const data = await response.json();

    if (response.ok) {
        const botMsg = data.answer.message;
        const link = data.urls && data.urls[0] ? data.urls[0] : null;

        // Si hay enlace, reemplazamos **Biodiversity** por un link clicable
        let formattedMsg = botMsg;
        if (link) {
            formattedMsg = botMsg.replace(
            /\*\*(.*?)\*\*/g,
            `<a href="${link}" target="_blank" class="chat-link">$1</a>`
            );
        }
        addMessage("bot", formattedMsg);
    } else {
        addMessage("bot", "Error al procesar tu solicitud.");
    }

  } catch (error) {
    console.error(error);
    addMessage("bot", "Error de conexión con el servidor.");
  }
});

function addMessage(sender, text) {
  const msg = document.createElement("div");
  msg.classList.add("message", sender);
  msg.innerHTML = text;
  chatMessages.appendChild(msg);
  chatMessages.scrollTop = chatMessages.scrollHeight;
}