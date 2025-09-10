let currentTool = "Chat";
let pendingFile = null;

const toolPrompts = {
  "Chat": ["👋 Tell me about my dataset", "📝 Summarize my data", "🤔 What should I analyze?"],
  "Analysis": ["🔍 Show missing values", "📊 Column stats", "⚠️ Detect outliers"],
  "EDA": ["📈 Distribution of columns", "📦 Boxplots", "🔥 Correlation heatmap"],
  "SQL": ["🔝 Top 10 rows", "💰 Avg revenue by category", "📊 Group by date"],
  "Visualization": ["📈 Trend over time", "📊 Bar chart by category", "🗺️ Geo distribution"],
  "Insights": ["💡 5 key insights", "🎯 Main trends", "📋 Summarize findings"]
};

function renderSuggestions(tool) {
  const suggBox = document.getElementById("suggestions");
  suggBox.innerHTML = "";
  toolPrompts[tool].forEach(p => {
    const chip = document.createElement("div");
    chip.className = "suggestion-chip";
    chip.innerText = p;
    chip.onclick = () => sendPrompt(p);
    suggBox.appendChild(chip);
  });
}

async function sendPrompt(prompt) {
  const chatBox = document.getElementById("chat-container");
  chatBox.innerHTML += `<div class="chat-message user"><div class="bubble">${prompt}</div></div>`;
  const res = await fetch("/prompt", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({prompt})
  });
  const data = await res.json();
  chatBox.innerHTML += `<div class="chat-message assistant"><div class="bubble">${marked.parse(data.response)}</div></div>`;
  chatBox.scrollTop = chatBox.scrollHeight;
}

document.getElementById("file-upload").addEventListener("change", async (e) => {
  const file = e.target.files[0];
  if (file) {
    const formData = new FormData();
    formData.append("file", file);
    let res = await fetch("/upload", { method: "POST", body: formData });
    let data = await res.json();
    const chatBox = document.getElementById("chat-container");
    chatBox.innerHTML += `<div class="chat-message system"><div class="bubble">${data.message}</div></div>`;
    chatBox.scrollTop = chatBox.scrollHeight;
  }
});

document.getElementById("send-btn").addEventListener("click", async () => {
  const userInput = document.getElementById("user-input").value;
  if (!userInput) return;

  const chatBox = document.getElementById("chat-container");
  chatBox.innerHTML += `<div class="chat-message user"><div class="bubble">${userInput}</div></div>`;
  const res = await fetch("/chat", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ message: userInput, tool: currentTool })
  });
  const data = await res.json();
  chatBox.innerHTML += `<div class="chat-message assistant"><div class="bubble">${marked.parse(data.response)}</div></div>`;
  document.getElementById("user-input").value = "";
  chatBox.scrollTop = chatBox.scrollHeight;
});

document.querySelectorAll("#tool-list li").forEach(item => {
  item.addEventListener("click", () => {
    document.querySelector("#tool-list li.active").classList.remove("active");
    item.classList.add("active");
    currentTool = item.dataset.tool;
    document.getElementById("tool-title").innerText = `${currentTool} Assistant`;
    renderSuggestions(currentTool);
  });
});

document.getElementById("clear-chat").addEventListener("click", async () => {
  await fetch("/clear", { method: "POST" });
  document.getElementById("chat-container").innerHTML = "";
});

renderSuggestions("Chat");
