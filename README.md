# DocQ - Document Q&A RAG Agent

A personal document Q&A system with RAG (Retrieval-Augmented Generation) capabilities. Upload documents and ask questions to get AI-powered answers with source citations.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/theshauryas1/DocQ-RAG-Agent-Development/blob/main/DocQ_Colab.ipynb)

![DocQ Screenshot](./docs/screenshot.png)

## Features

- 📄 **Multi-format Support**: PDF, DOCX, TXT, Markdown, CSV, JSON, HTML
- 🤖 **3 LLM Options**: Ollama (local free), HuggingFace (cloud free), OpenAI (paid)
- 📚 **Source Citations**: Every answer includes document references
- 💬 **Chat History**: Persistent conversations with session management
- 🎨 **Modern UI**: Dark mode with glassmorphism design
- 🌐 **Colab Support**: Run in Google Colab with local Ollama via ngrok

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- (Optional) [Ollama](https://ollama.ai) for local AI

### 1. Setup Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Create .env file (copy from example)
copy .env.example .env

# Run the server
python main.py
```

Backend runs at: http://localhost:8000

### 2. Setup Frontend

```bash
cd frontend

# Install dependencies
npm install

# Run dev server
npm run dev
```

Frontend runs at: http://localhost:5173

### 3. Configure LLM

1. Open http://localhost:5173
2. Go to **Settings**
3. Choose your LLM provider:
   - **Ollama**: Run `ollama pull mixtral:8x7b` first
   - **HuggingFace**: Get free API key from [huggingface.co](https://huggingface.co/settings/tokens)
   - **OpenAI**: Get API key from [platform.openai.com](https://platform.openai.com/api-keys)

## Usage

1. **Upload Documents**: Go to Documents tab and upload PDF, DOCX, or other files
2. **Ask Questions**: Go to Chat tab and ask anything about your documents
3. **View Sources**: Each answer shows which documents the information came from

## Project Structure

```
Doc Q&A RAG Agent/
├── backend/
│   ├── main.py              # FastAPI app
│   ├── config.py            # Settings
│   ├── models.py            # Data models
│   ├── routes/              # API endpoints
│   │   ├── documents.py
│   │   ├── chat.py
│   │   └── settings.py
│   ├── services/            # Business logic
│   │   ├── document_processor.py
│   │   ├── vector_store.py
│   │   ├── llm_router.py
│   │   ├── rag_engine.py
│   │   └── chat_history.py
│   └── data/                # Storage (auto-created)
└── frontend/
    ├── src/
    │   ├── App.jsx
    │   ├── components/
    │   └── api/
    └── package.json
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/documents/upload` | Upload a document |
| GET | `/api/documents` | List all documents |
| DELETE | `/api/documents/{id}` | Delete a document |
| POST | `/api/chat` | Send a question |
| GET | `/api/chat/sessions` | List chat sessions |
| GET | `/api/settings/llm` | Get LLM settings |
| PUT | `/api/settings/llm` | Update LLM provider |

## Tech Stack

- **Backend**: FastAPI, ChromaDB, LangChain, sentence-transformers
- **Frontend**: React, Vite, Axios
- **Database**: SQLite (chat history), ChromaDB (vectors)
- **LLMs**: Ollama, HuggingFace Inference API, OpenAI

## License

MIT
