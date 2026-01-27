# 🤖 RepoPilot AI

> **Your Intelligent Engineering Assistant**

RepoPilot AI is a streamlined, no-nonsense AI Agent powered by **NVIDIA Nemotron-3**. It provides direct, reasoning-capable answers to your coding questions without the complexity of local indexing or heavy vector databases.

## ✨ Features

-   💬 **Direct AI Chat**: Instant access to a powerful coding model.
-   💭 **Reasoning Mode**: Toggle step-by-step thinking for complex architectural questions.
-   🚀 **Fast & Lightweight**: Zero local processing overhead. No "Loading Repository" waits.
-   🔒 **Secure**: Your code stays local unless you explicitly paste it into the chat.

## 🏗️ Architecture

A clean, minimalist architecture focused on speed:

```
RepoPilot-AI/
├── frontend/           # Streamlit Chat Interface
├── ml_models/          # OpenAI/OpenRouter Client
├── config/             # Settings
└── .env                # API Keys
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

1.  Create `.env` file from example:
    ```bash
    cp .env.example .env
    ```
2.  Add your OpenRouter API Key to `.env`:
    ```
    OPENROUTER_API_KEY=sk-or-v1-...
    ```

### 3. Run the App

```bash
streamlit run frontend/app.py
```

## 📋 Requirements

-   Python 3.9+
-   Internet connection (for OpenRouter API)

## 📄 License

MIT License
