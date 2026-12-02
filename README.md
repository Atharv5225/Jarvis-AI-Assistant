# Jarvis AI Assistant

A Python-based desktop AI assistant powered locally by **Google's Gemma 3 LLM via Ollama**, featuring a graphical user interface (GUI), voice interaction, system automation, and persistent SQLite storage.

## Features

- **Local LLM Intelligence (`test_ai.py`):** Integrates with **Ollama's local API (`localhost:11434`)** running the **Gemma 3** model for fast, private, zero-cost natural language generation.
- **Voice Interaction:** Hands-free Speech-to-Text command recognition and Text-to-Speech voice responses.
- **Interactive GUI (`jarvis_gui.py`):** Clean desktop interface with a settings panel and conversation history export.
- **System Automation (`script.py`):** Executes local system commands including file management, web searches, and application launching.
- **Persistent Memory (`jarvis.db`):** Uses SQLite to store user preferences, conversation history, and task data locally.

## Tech Stack

- **Language:** Python 3.x
- **LLM Engine:** Ollama (`gemma3` via local REST/Python API)
- **Database:** SQLite (`sqlite3`)
- **IDE:** PyCharm

## Project Structure

```text
Jarvis-AI-Assistant/
├── jarvis_gui.py   # Graphical user interface entry point
├── script.py       # Main assistant logic, voice, and automation handlers
├── test_ai.py      # Ollama & Gemma 3 API integration module
└── jarvis.db       # Local SQLite database
```

## Getting Started

### Prerequisites
1. Install [Ollama](https://ollama.com/) on your system.
2. Pull the **Gemma 3** model locally:
   ```bash
   ollama pull gemma3
   ```
   *(Make sure the Ollama service is running in the background before launching the assistant.)*

### 1. Clone the Repository
```bash
git clone https://github.com/Atharv5225/Jarvis-AI-Assistant.git
cd Jarvis-AI-Assistant


### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```
*(Tip: Run `pip freeze > requirements.txt` in your project terminal to generate this file automatically.)*

### 3. Run the Assistant
Launch the application via the GUI:
```bash
python jarvis_gui.py
```

## Author

**Atharv**  
GitHub: [@Atharv5225](https://github.com/Atharv5225)
