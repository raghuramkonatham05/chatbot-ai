from flask import Flask, request, jsonify, Response, session
import google.generativeai as genai
from dotenv import load_dotenv
import os

# === Load environment variables ===
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# === Configure Gemini API ===
genai.configure(api_key=GOOGLE_API_KEY)

app = Flask(__name__)
app.secret_key = os.urandom(24)  # For session handling

@app.route("/")
def index():
    return Response("""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>AskRam</title>
  <style>
    :root {
      --accent-color: #6a00ff;
      --bot-bg: #f0f0f0;
      --user-bg: #1aaf5d;
      --bg-color: #ffffff;
      --text-color: #000;
    }

    [data-theme="dark"] {
      --bg-color: #1e1e1e;
      --text-color: #fff;
      --bot-bg: #2c2c2e;
      --user-bg: #30d158;
    }

    body {
      margin: 0;
      padding: 0;
      font-family: 'Segoe UI', sans-serif;
      background-color: var(--bg-color);
      color: var(--text-color);
      display: flex;
      height: 100vh;
      overflow: hidden;
    }

    .sidebar {
      width: 260px;
      border-right: 1px solid #ccc;
      padding: 30px 20px;
      display: flex;
      flex-direction: column;
      gap: 30px;
      background: var(--bg-color);
    }

    .theme-selector {
      display: flex;
      gap: 16px;
      align-items: center;
    }

    .theme-option {
      padding: 12px 18px;
      border: 2px solid var(--accent-color);
      border-radius: 12px;
      cursor: pointer;
      font-weight: bold;
    }

    .color-palette {
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
    }

    .color-dot {
      width: 26px;
      height: 26px;
      border-radius: 50%;
      cursor: pointer;
      border: 2px solid transparent;
    }

    .chat-section {
      flex: 1;
      display: flex;
      flex-direction: column;
    }

    .chat-header {
      background-color: var(--accent-color);
      color: white;
      padding: 20px;
      text-align: center;
    }

    .chat-title {
      font-size: 24px;
      font-weight: bold;
      margin-bottom: 5px;
      display: flex;
      justify-content: center;
      align-items: center;
      gap: 10px;
    }

    .chat-title img {
      width: 28px;
      height: 28px;
    }

    .chat-tagline {
      font-size: 14px;
      font-weight: 400;
      opacity: 0.95;
    }

    .chat-box {
      flex: 1;
      padding: 20px;
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      gap: 12px;
      background-color: var(--bg-color);
    }

    .message {
      max-width: 65%;
      padding: 12px 16px;
      border-radius: 18px;
      font-size: 15px;
      line-height: 1.5;
    }

    .bot {
      align-self: flex-start;
      background-color: var(--bot-bg);
      color: var(--text-color);
      border-bottom-left-radius: 0;
    }

    .user {
      align-self: flex-end;
      background-color: var(--user-bg);
      color: white;
      border-bottom-right-radius: 0;
    }

    .input-area {
      display: flex;
      padding: 16px;
      border-top: 1px solid #ccc;
      background-color: var(--bg-color);
    }

    .input-area input {
      flex: 1;
      padding: 12px 16px;
      border-radius: 20px;
      font-size: 15px;
      border: 1px solid #ccc;
      outline: none;
      background: var(--bg-color);
      color: var(--text-color);
    }

    .input-area button {
      margin-left: 10px;
      background-color: var(--accent-color);
      border: none;
      color: white;
      padding: 10px 20px;
      border-radius: 20px;
      cursor: pointer;
    }
  </style>
</head>
<body data-theme="light" onload="initChat()">
  <div class="sidebar">
    <h3>Customize AskRam</h3>
    <div class="theme-selector">
      <div class="theme-option" onclick="setTheme('light')">☀️ Light</div>
      <div class="theme-option" onclick="setTheme('dark')">🌙 Dark</div>
    </div>
    <h4>Accent color</h4>
    <div class="color-palette">
      <div class="color-dot" onclick="setAccent('#6a00ff')" style="background-color:#6a00ff;"></div>
      <div class="color-dot" onclick="setAccent('#ff3b30')" style="background-color:#ff3b30;"></div>
      <div class="color-dot" onclick="setAccent('#ff9500')" style="background-color:#ff9500;"></div>
      <div class="color-dot" onclick="setAccent('#34c759')" style="background-color:#34c759;"></div>
      <div class="color-dot" onclick="setAccent('#007aff')" style="background-color:#007aff;"></div>
      <div class="color-dot" onclick="setAccent('#9b59b6')" style="background-color:#9b59b6;"></div>
    </div>
  </div>
  <div class="chat-section">
    <div class="chat-header">
      <div class="chat-title">
        <img src="https://img.icons8.com/ios-filled/50/ffffff/robot-2.png" />
        AskRam
      </div>
      <div class="chat-tagline">Your Everyday AI Buddy</div>
    </div>
    <div class="chat-box" id="chat-box"></div>
    <div class="input-area">
      <input type="text" id="user-input" placeholder="Ask something..." onkeydown="if(event.key==='Enter') sendMessage()" />
      <button onclick="sendMessage()">Send</button>
    </div>
  </div>

  <script>
    function setTheme(mode) {
      document.body.setAttribute("data-theme", mode);
    }

    function setAccent(color) {
      document.documentElement.style.setProperty("--accent-color", color);
    }

    function addMessage(message, sender) {
      const box = document.getElementById("chat-box");
      const div = document.createElement("div");
      div.className = "message " + sender;
      div.textContent = message;
      box.appendChild(div);
      box.scrollTop = box.scrollHeight;
    }

    async function sendMessage() {
      const input = document.getElementById("user-input");
      const msg = input.value.trim();
      if (!msg) return;
      addMessage(msg, "user");
      input.value = "";
      const res = await fetch("/ask", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({message: msg})
      });
      const data = await res.json();
      addMessage(data.reply, "bot");
    }

    async function initChat() {
      const res = await fetch("/ask", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({message: "__init__"})
      });
      const data = await res.json();
      addMessage(data.reply, "bot");
    }
  </script>
</body>
</html>
""", mimetype="text/html")


@app.route("/ask", methods=["POST"])
def ask():
    user_input = request.json.get("message", "")
    if user_input == "__init__":
        return jsonify({"reply": "Hi there! 👋 I'm AskRam, your everyday AI buddy. How can I help you today?"})

    # Start new chat session if user doesn't have one
    if "chat" not in session:
        session["chat"] = []

    try:
        model = genai.GenerativeModel("gemini-2.0-flash")
        chat = model.start_chat(history=session["chat"])
        response = chat.send_message(user_input)
        session["chat"].append({"role": "user", "parts": [user_input]})
        session["chat"].append({"role": "model", "parts": [response.text]})
        return jsonify({"reply": response.text})
    except Exception as e:
        return jsonify({"reply": f"⚠️ Error: {str(e)}"})


if __name__ == "__main__":
    app.run(debug=True)
