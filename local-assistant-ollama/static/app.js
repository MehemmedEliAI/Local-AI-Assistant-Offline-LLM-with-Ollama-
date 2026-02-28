const messagesEl = document.getElementById("messages");
const inputEl = document.getElementById("input");
const sendBtn = document.getElementById("send-btn");
const clearBtn = document.getElementById("clear-btn");
const modelSelectEl = document.getElementById("model-select");
const errorBannerEl = document.getElementById("error-banner");

const state = {
  messages: [],
  isStreaming: false,
};

function addMessage(role, content) {
  state.messages.push({ role, content });
  renderMessages();
}

function updateLastAssistantContent(delta) {
  const last = state.messages[state.messages.length - 1];
  if (!last || last.role !== "assistant") {
    state.messages.push({ role: "assistant", content: delta });
  } else {
    last.content += delta;
  }
  renderMessages();
}

function renderMessages() {
  messagesEl.innerHTML = "";
  for (const msg of state.messages) {
    const item = document.createElement("div");
    item.className = `message message-${msg.role}`;
    const roleEl = document.createElement("div");
    roleEl.className = "message-role";
    roleEl.textContent = msg.role === "user" ? "You" : "Assistant";
    const contentEl = document.createElement("div");
    contentEl.className = "message-content";
    contentEl.textContent = msg.content;
    item.appendChild(roleEl);
    item.appendChild(contentEl);
    messagesEl.appendChild(item);
  }
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function setError(message) {
  if (!message) {
    errorBannerEl.textContent = "";
    errorBannerEl.classList.add("hidden");
  } else {
    errorBannerEl.textContent = message;
    errorBannerEl.classList.remove("hidden");
  }
}

async function sendMessage() {
  const text = inputEl.value.trim();
  if (!text || state.isStreaming) {
    return;
  }

  setError("");

  addMessage("user", text);
  inputEl.value = "";

  const payload = {
    messages: state.messages.map((m) => ({
      role: m.role,
      content: m.content,
    })),
    model: modelSelectEl.value || null,
  };

  state.isStreaming = true;
  sendBtn.disabled = true;
  inputEl.disabled = true;

  try {
    const resp = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!resp.ok || !resp.body) {
      setError(`Request failed with status ${resp.status}`);
      state.isStreaming = false;
      sendBtn.disabled = false;
      inputEl.disabled = false;
      return;
    }

    const reader = resp.body.getReader();
    const decoder = new TextDecoder("utf-8");

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      const chunk = decoder.decode(value, { stream: true });
      updateLastAssistantContent(chunk);
    }
  } catch (err) {
    console.error(err);
    setError("Failed to talk to the backend. Is the server running?");
  } finally {
    state.isStreaming = false;
    sendBtn.disabled = false;
    inputEl.disabled = false;
    inputEl.focus();
  }
}

function clearChat() {
  state.messages = [];
  renderMessages();
}

sendBtn.addEventListener("click", () => {
  sendMessage();
});

clearBtn.addEventListener("click", () => {
  clearChat();
});

inputEl.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && event.ctrlKey) {
    event.preventDefault();
    sendMessage();
  }
});

// Initial focus
inputEl.focus();

