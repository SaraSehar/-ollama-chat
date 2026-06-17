# 🤖 Ollama Chat — Streamlit Interface for Local LLMs

A clean, dark-themed Streamlit web interface for chatting with locally hosted LLMs via [Ollama](https://ollama.com). No internet required after setup — completely private.

---

## ✨ Features

- 🔴🟢 **Live Ollama status** indicator
- 🧠 **Auto-detects** all locally pulled models
- 💬 **Streaming responses** — text appears word-by-word
- 🗂️ **Conversation history** with timestamps
- ⚙️ **Adjustable** temperature, max tokens, and system prompt
- 📊 **Session stats** — message count & average response time
- 💾 **Export chat** as `.txt`
- 🗑️ **Reset** button to start fresh

---

## 🖥️ Screenshot

> Chat bubbles, sidebar settings, live streaming — all in a dark themed UI.

---

## 🚀 Full Setup Guide

### Step 1 — Install Python

Download Python 3.9+ from [python.org](https://python.org/downloads).

Verify installation:
```bash
python --version
# Expected: Python 3.x.x
```

---

### Step 2 — Install Ollama

**macOS / Linux:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Windows:**  
Download the installer from [ollama.com/download](https://ollama.com/download) and run it.

Verify:
```bash
ollama --version
```

---

### Step 3 — Pull a Language Model

```bash
# Lightweight model (~4 GB) — recommended for beginners
ollama pull llama3

# Other great options:
ollama pull mistral          # Fast and capable
ollama pull phi3             # Very lightweight (~2 GB)
ollama pull codellama        # Great for coding tasks
ollama pull gemma2           # Google's model
```

List your pulled models anytime:
```bash
ollama list
```

---

### Step 4 — Start Ollama Server

```bash
ollama serve
```

> Keep this terminal open. Ollama listens on `http://localhost:11434`.

---

### Step 5 — Clone or Download This Project

**Option A — Clone from GitHub:**
```bash
git clone https://github.com/YOUR_USERNAME/ollama-chat.git
cd ollama-chat
```

**Option B — Download ZIP:**  
Click **Code → Download ZIP** on GitHub, then unzip and open the folder.

---

### Step 6 — Create a Virtual Environment

```bash
# Create
python -m venv venv

# Activate — macOS/Linux:
source venv/bin/activate

# Activate — Windows (Command Prompt):
venv\Scripts\activate

# Activate — Windows (PowerShell):
venv\Scripts\Activate.ps1
```

You'll see `(venv)` in your terminal prompt when active.

---

### Step 7 — Install Dependencies

```bash
pip install -r requirements.txt
```

---

### Step 8 — Run the App

```bash
streamlit run app.py
```

Your browser will open automatically at **http://localhost:8501** 🎉

---

## 📁 Project Structure

```
ollama-chat/
├── app.py               # Main Streamlit application
├── requirements.txt     # Python dependencies
├── .gitignore           # Files excluded from Git
└── README.md            # This file
```

---

## ⚙️ Configuration

All settings are in the **sidebar** — no code changes needed:

| Setting | Description |
|---|---|
| Model | Switch between any pulled Ollama model |
| Temperature | 0 = deterministic, 1–2 = creative |
| Max Tokens | Limits response length |
| System Prompt | Sets AI personality/instructions |

---

## 🐛 Troubleshooting

| Problem | Fix |
|---|---|
| "Ollama Offline" badge | Run `ollama serve` in a terminal |
| No models in dropdown | Run `ollama pull llama3` |
| App won't start | Ensure `(venv)` is active and deps installed |
| Slow responses | Use a smaller model like `phi3` |
| Port conflict | `streamlit run app.py --server.port 8502` |

---

## 🔧 Pushing to GitHub

See the **GitHub Push Guide** section in the step-by-step instructions.

---

## 📄 License

MIT — free to use, modify, and distribute.