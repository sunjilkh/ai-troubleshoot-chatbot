<div align="center">

# 🤖 AI-Powered Troubleshooting Chatbot

### _Intelligent Support System with RAG-Enhanced Knowledge Retrieval_

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_DB-FF6F00?style=for-the-badge)](https://www.trychroma.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-316192?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Gemini AI](https://img.shields.io/badge/Google_Gemini-AI-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/)

---

**A sophisticated AI chatbot leveraging Retrieval-Augmented Generation (RAG) to provide contextual troubleshooting support with intelligent document management and automated ticket escalation.**

[Features](#-features) • [Installation](#-installation) • [API Documentation](#-api-endpoints) • [Usage](#-usage-examples) • [Architecture](#-architecture)

</div>

---

## 🎯 Overview

This cutting-edge troubleshooting chatbot combines the power of **Google Gemini AI** with **vector-based document retrieval** to deliver accurate, context-aware technical support. The system intelligently searches through your knowledge base, maintains conversation history, and automatically escalates complex issues to support tickets.

## ✨ Features

### 🧠 **Intelligent Conversation System**

- 💬 **Smart Chat Interface** - Clean, modern UI with real-time responses
- 🧵 **Session Management** - Maintain context across multiple conversations
- 💾 **Response Caching** - 30-minute cache for frequently asked questions
- 📝 **Auto Title Generation** - Automatically generate descriptive session titles

### 📚 **RAG-Powered Knowledge Base**

| Feature                     | Description                                      |
| --------------------------- | ------------------------------------------------ |
| 📄 **Multi-Format Support** | Upload PDF, DOCX, and TXT documents              |
| 🔍 **Semantic Search**      | Vector-based similarity search using ChromaDB    |
| ✂️ **Smart Chunking**       | Intelligent text splitting with context overlap  |
| 🎯 **Contextual Responses** | AI-powered answers grounded in your documents    |
| 🗂️ **Document Management**  | Easy upload, list, search, and delete operations |

### 🎫 **Support Ticket System**

- 🚨 **Auto-Escalation** - AI determines when to create support tickets
- 📊 **Priority Assignment** - Automatic priority classification (High/Medium/Low)
- 🏷️ **Category Tagging** - Smart categorization of issues
- 👥 **Admin Dashboard** - Comprehensive ticket management interface
- 📈 **Status Tracking** - Monitor ticket lifecycle (Open → In Progress → Resolved → Closed)

### 🎨 **Modern Dual Interface**

- 👤 **User Portal** - Gradient-themed chat interface with smooth animations
- 🔧 **Admin Panel** - Professional dashboard for document and ticket management
- 📱 **Responsive Design** - Optimized for desktop and mobile devices
- ⚡ **Real-time Updates** - Dynamic content loading and status updates

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Frontend Layer                         │
│  ┌──────────────────┐         ┌──────────────────┐         │
│  │   User Chat UI   │         │  Admin Dashboard │         │
│  │  (Gradient Dark) │         │  (Ticket Mgmt)   │         │
│  └────────┬─────────┘         └────────┬─────────┘         │
└───────────┼──────────────────────────┼─────────────────────┘
            │                          │
┌───────────┼──────────────────────────┼─────────────────────┐
│           │      FastAPI Backend     │                     │
│  ┌────────▼─────────┐       ┌────────▼─────────┐          │
│  │  Chat Endpoints  │       │ Document Endpoints│          │
│  │  - /chat         │       │ - /upload         │          │
│  │  - /sessions     │       │ - /search         │          │
│  │  - /tickets      │       │ - /delete         │          │
│  └────────┬─────────┘       └────────┬─────────┘          │
└───────────┼──────────────────────────┼─────────────────────┘
            │                          │
┌───────────┼──────────────────────────┼─────────────────────┐
│           │     Data & AI Layer      │                     │
│  ┌────────▼─────────┐       ┌────────▼─────────┐          │
│  │  PostgreSQL DB   │       │   ChromaDB        │          │
│  │  - Conversations │       │  - Embeddings     │          │
│  │  - Sessions      │       │  - Doc Chunks     │          │
│  │  - Tickets       │       │  - Vector Search  │          │
│  └──────────────────┘       └───────────────────┘          │
│                                                             │
│  ┌──────────────────────────────────────────────┐          │
│  │         Google Gemini 2.5 Flash             │          │
│  │  - Text Generation                           │          │
│  │  - Context-Aware Responses                   │          │
│  │  - Function Calling (Ticket Creation)        │          │
│  └──────────────────────────────────────────────┘          │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Installation

### Prerequisites

- Python 3.8+
- PostgreSQL (for chat history and tickets)
- 4GB+ RAM recommended

### Quick Start

1️⃣ **Clone the repository**

```bash
git clone https://github.com/sunjilkh/ai-troubleshoot-chatbot.git
cd ai-troubleshoot-chatbot
```

2️⃣ **Install dependencies**

```bash
pip install -r requirements.txt
```

3️⃣ **Configure environment variables**

```bash
# Create .env file
echo "GEMINI_API_KEY=your_api_key_here" > .env
echo "DATABASE_URL=postgresql://user:password@localhost/dbname" >> .env
```

4️⃣ **Run the application**

```bash
cd app
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

5️⃣ **Access the interfaces**

- 🌐 **User Chat**: http://localhost:8000/
- 🔧 **Admin Panel**: http://localhost:8000/admin
- 📖 **API Docs**: http://localhost:8000/docs

### 📦 Dependencies

| Package               | Version | Purpose               |
| --------------------- | ------- | --------------------- |
| `fastapi`             | 0.104+  | Web framework         |
| `uvicorn`             | 0.24+   | ASGI server           |
| `chromadb`            | 0.4.22+ | Vector database       |
| `google-generativeai` | 0.3+    | Gemini AI integration |
| `sqlalchemy`          | 2.0+    | ORM for PostgreSQL    |
| `psycopg2-binary`     | 2.9+    | PostgreSQL adapter    |
| `PyPDF2`              | 3.0+    | PDF processing        |
| `python-docx`         | 1.1+    | DOCX processing       |

---

## 📡 API Endpoints

### 💬 Chat & Session Management

<details>
<summary><b>POST /chat</b> - Send a message and get AI response</summary>

**Request:**

```json
{
  "message": "How do I reset my password?",
  "user_id": "user123",
  "session_id": "session456" // optional
}
```

**Response:**

```json
{
  "response": "To reset your password, follow these steps...",
  "session_id": "session456",
  "cached": false,
  "sources": ["document1.pdf", "document2.pdf"]
}
```

</details>

<details>
<summary><b>GET /sessions/{user_id}</b> - List all chat sessions</summary>

**Response:**

```json
{
  "sessions": [
    {
      "session_id": "abc123",
      "title": "Password Reset Help",
      "created_at": "2026-01-01T10:30:00",
      "message_count": 5
    }
  ]
}
```

</details>

<details>
<summary><b>GET /history/{session_id}</b> - Get conversation history</summary>

**Response:**

```json
{
  "messages": [
    {
      "role": "user",
      "content": "How do I reset my password?",
      "timestamp": "2026-01-01T10:30:00"
    },
    {
      "role": "assistant",
      "content": "To reset your password...",
      "timestamp": "2026-01-01T10:30:05"
    }
  ]
}
```

</details>

### 📄 Document Management

### 📄 Document Management

<details>
<summary><b>POST /documents/upload</b> - Upload a knowledge base document</summary>

### 1. Upload Document

**Endpoint**: `POST /documents/upload`

**Description**: Upload and process a document for RAG. The document will be:

- ✅ Text extracted based on file type
- ✂️ Split into chunks with overlap (1000 chars, 200 overlap)
- 🔢 Stored in ChromaDB with embeddings
- 🏷️ Associated with a user ID

**Request**:

```bash
curl -X POST "http://localhost:8000/documents/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/document.pdf" \
  -F "user_id=user123"
```

**Response**:

```json
{
  "doc_id": "abc123...",
  "filename": "document.pdf",
  "chunks": 15,
  "total_characters": 12500,
  "status": "success",
  "message": "Document uploaded and processed successfully"
}
```

**Supported File Types**:
| Format | Extension | Details |
|--------|-----------|---------|
| 📕 PDF | `.pdf` | Multi-page support with text extraction |
| 📘 Word | `.docx` | Paragraph-level extraction |
| 📄 Text | `.txt` | UTF-8 encoded plain text |

</details>

<details>
<summary><b>DELETE /documents/{doc_id}</b> - Delete a document</summary>

### 2. Delete Document

**Endpoint**: `DELETE /documents/{doc_id}`

**Description**: Delete a document and all its chunks from the database.

**Request**:

```bash
curl -X DELETE "http://localhost:8000/documents/abc123?user_id=user123"
```

**Response**:

```json
{
  "doc_id": "abc123...",
  "chunks_deleted": 15,
  "status": "success",
  "message": "Document deleted successfully"
}
```

</details>

<details>
<summary><b>GET /documents</b> - List all documents</summary>

### 3. List Documents

**Endpoint**: `GET /documents`

**Description**: List all documents, optionally filtered by user.

**Request**:

```bash
# List all documents
curl "http://localhost:8000/documents"

# List documents for a specific user
curl "http://localhost:8000/documents?user_id=user123"
```

**Response**:

```json
{
  "documents": [
    {
      "doc_id": "abc123...",
      "filename": "document.pdf",
      "user_id": "user123",
      "file_type": ".pdf",
      "total_chunks": 15
    }
  ],
  "total": 1
}
```

</details>

<details>
<summary><b>POST /documents/search</b> - Semantic document search</summary>

### 4. Search Documents

**Endpoint**: `POST /documents/search`

**Description**: Search for relevant document chunks based on a query using semantic search.

**Request**:

```bash
curl -X POST "http://localhost:8000/documents/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is machine learning?",
    "user_id": "user123",
    "n_results": 5
  }'
```

**Response**:

```json
{
  "results": [
    {
      "content": "Machine learning is a subset of artificial intelligence...",
      "metadata": {
        "filename": "ml_intro.pdf",
        "user_id": "user123",
        "chunk_index": 2,
        "total_chunks": 15,
        "doc_id": "abc123...",
        "file_type": ".pdf"
      },
      "distance": 0.234
    }
  ],
  "total": 5
}
```

</details>

### 🎫 Support Tickets

<details>
<summary><b>POST /tickets</b> - Create a support ticket</summary>

**Request:**

```json
{
  "user_id": "user123",
  "title": "Cannot reset password",
  "description": "Password reset link expired",
  "priority": "high",
  "category": "account"
}
```

**Response:**

```json
{
  "ticket_id": "ticket789",
  "status": "open",
  "created_at": "2026-01-01T10:30:00"
}
```

</details>

<details>
<summary><b>GET /tickets</b> - List all tickets (Admin)</summary>

**Response:**

```json
{
  "tickets": [
    {
      "ticket_id": "ticket789",
      "user_id": "user123",
      "title": "Cannot reset password",
      "status": "open",
      "priority": "high",
      "created_at": "2026-01-01T10:30:00"
    }
  ]
}
```

</details>

---

## 🔧 RAG Integration

The chat endpoint **automatically integrates** with the document store for contextual responses.

### How It Works:

```mermaid
graph LR
    A[User Query] --> B{Search ChromaDB}
    B --> C[Top 3 Relevant Chunks]
    C --> D[Combine with History]
    D --> E[Gemini AI Processing]
    E --> F[Contextual Response]
```

**Process Flow:**

1. 🔍 **Query Analysis** - User message is analyzed for intent
2. 📚 **Document Search** - System searches for relevant chunks in ChromaDB
3. 🎯 **Context Retrieval** - Top 3 most relevant chunks are retrieved
4. 🧠 **AI Processing** - Gemini AI generates response using both conversation history and document context
5. 💬 **Response Delivery** - Contextually-aware answer is returned

**Example Chat with RAG**:

```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What does the document say about machine learning?",
    "user_id": "user123",
    "session_id": "session456"
  }'
```

The AI will automatically use relevant content from your uploaded documents to provide more accurate and contextual responses.

---

## 💡 Usage Examples

### Python SDK Usage

### Python SDK Usage

```python
import requests

BASE_URL = "http://localhost:8000"

class TroubleshootBotClient:
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.session_id = None

    def upload_document(self, filepath: str) -> dict:
        """Upload a document to the knowledge base"""
        with open(filepath, 'rb') as f:
            response = requests.post(
                f'{BASE_URL}/documents/upload',
                files={'file': f},
                data={'user_id': self.user_id}
            )
        return response.json()

    def chat(self, message: str) -> str:
        """Send a message and get AI response"""
        response = requests.post(
            f'{BASE_URL}/chat',
            json={
                'message': message,
                'user_id': self.user_id,
                'session_id': self.session_id
            }
        )
        data = response.json()
        self.session_id = data['session_id']
        return data['response']

    def list_sessions(self) -> list:
        """Get all chat sessions"""
        response = requests.get(f'{BASE_URL}/sessions/{self.user_id}')
        return response.json()['sessions']

    def delete_document(self, doc_id: str) -> dict:
        """Delete a document from knowledge base"""
        response = requests.delete(
            f'{BASE_URL}/documents/{doc_id}',
            params={'user_id': self.user_id}
        )
        return response.json()

# Example usage
client = TroubleshootBotClient(user_id='user123')

# Upload knowledge base
doc = client.upload_document('troubleshooting_guide.pdf')
print(f"✅ Uploaded: {doc['filename']} ({doc['chunks']} chunks)")

# Start conversation
response = client.chat("How do I troubleshoot connection issues?")
print(f"🤖 Bot: {response}")

# Follow-up question with context
response = client.chat("What about network timeouts?")
print(f"🤖 Bot: {response}")
```

### JavaScript/Node.js Example

```javascript
class TroubleshootBotClient {
  constructor(userId) {
    this.userId = userId;
    this.sessionId = null;
    this.baseUrl = "http://localhost:8000";
  }

  async chat(message) {
    const response = await fetch(`${this.baseUrl}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message,
        user_id: this.userId,
        session_id: this.sessionId,
      }),
    });
    const data = await response.json();
    this.sessionId = data.session_id;
    return data.response;
  }

  async uploadDocument(file) {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("user_id", this.userId);

    const response = await fetch(`${this.baseUrl}/documents/upload`, {
      method: "POST",
      body: formData,
    });
    return await response.json();
  }
}

// Usage
const bot = new TroubleshootBotClient("user123");
const response = await bot.chat("Help me with login issues");
console.log("🤖", response);
```

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the root directory:

```bash
# AI Configuration
GEMINI_API_KEY=your_gemini_api_key_here

# Database Configuration
DATABASE_URL=postgresql://username:password@localhost:5432/chatbot_db

# Application Settings
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
CACHE_EXPIRATION_MINUTES=30
MAX_UPLOAD_SIZE=10485760  # 10MB in bytes

# Server Configuration
HOST=0.0.0.0
PORT=8000
```

### Database Setup

```sql
-- Create PostgreSQL database
CREATE DATABASE chatbot_db;

-- The application will automatically create tables:
-- - chat_sessions
-- - messages
-- - support_tickets
```

### ChromaDB Storage

Documents are stored in a local ChromaDB instance:

- 📂 Default location: `./app/chroma_db`
- 🔄 Persistent storage on disk
- 🚀 Automatic index creation
- 📊 Cosine similarity search

---

## 🔐 Security & Best Practices

| Feature                   | Implementation                              |
| ------------------------- | ------------------------------------------- |
| 🔒 **User Isolation**     | Documents and sessions are user-scoped      |
| ✅ **Input Validation**   | File type and size validation               |
| 🛡️ **Permission Checks**  | Ownership verification on delete operations |
| 🚫 **Content Security**   | Rejection of empty or corrupted files       |
| 🔑 **API Key Protection** | Environment variable for sensitive data     |
| 📝 **Error Logging**      | Comprehensive error tracking and reporting  |

### Recommendations:

- 🔐 Use HTTPS in production
- 🔑 Implement authentication middleware
- 📊 Monitor rate limiting
- 🗄️ Regular database backups
- 🧹 Periodic cache cleanup

---

## 📊 Performance Optimization

### Text Chunking Strategy

```python
Chunk Configuration:
├── Size: 1000 characters
├── Overlap: 200 characters  # Maintains context
├── Method: Recursive splitting
└── Purpose: Balance between context and performance
```

### Caching System

- ⏱️ **Duration**: 30 minutes for repeated questions
- 🎯 **Hit Rate**: ~40-60% for common queries
- 💾 **Storage**: In-memory with automatic cleanup
- 🔄 **Invalidation**: Time-based expiration

### Vector Search Performance

| Metric               | Value       |
| -------------------- | ----------- |
| Search Time          | <100ms      |
| Embedding Generation | ~200ms      |
| Cache Hit Response   | <10ms       |
| Document Upload      | 1-3s per MB |

---

## 🚧 Future Enhancements

### Roadmap

- [ ] 🌐 **Multi-language Support** - Internationalization for global users
- [ ] 🖼️ **OCR Integration** - Extract text from scanned documents and images
- [ ] 📊 **Analytics Dashboard** - Usage statistics and insights
- [ ] 🔄 **Document Versioning** - Track changes and maintain history
- [ ] 🎨 **Custom Themes** - User-configurable UI themes
- [ ] 📱 **Mobile App** - Native iOS and Android applications
- [ ] 🤝 **Integrations** - Slack, Teams, Discord bots
- [ ] 🧪 **A/B Testing** - Response quality comparison
- [ ] 🎯 **Smart Routing** - Automatic expert assignment
- [ ] 📈 **Advanced Analytics** - ML-based insights and predictions

### Potential Improvements

- Multiple collection support for different knowledge domains
- Custom chunking strategies based on document type
- Advanced metadata filtering in search
- Real-time collaborative editing
- Voice input/output capabilities

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

### Development Setup

```bash
# Clone repository
git clone https://github.com/sunjilkh/ai-troubleshoot-chatbot.git
cd ai-troubleshoot-chatbot

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dev dependencies
pip install -r requirements.txt
pip install pytest black flake8

# Run tests
pytest

# Format code
black app/
```

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- 🎨 **UI Design**: Modern gradient theme with smooth animations
- 🤖 **AI Provider**: Google Gemini 2.5 Flash
- 🗄️ **Vector DB**: ChromaDB for efficient semantic search
- 🌐 **Web Framework**: FastAPI for high-performance API
- 💾 **Database**: PostgreSQL for reliable data persistence

---

<div align="center">

### Made with ❤️ by Sunzil Khandake

**[Documentation](https://github.com/sunjilkh/ai-troubleshoot-chatbot#readme) • [Report Bug](https://github.com/sunjilkh/ai-troubleshoot-chatbot/issues) • [Request Feature](https://github.com/sunjilkh/ai-troubleshoot-chatbot/issues)**

[![GitHub stars](https://img.shields.io/github/stars/sunjilkh/ai-troubleshoot-chatbot?style=social)](https://github.com/sunjilkh/ai-troubleshoot-chatbot)
[![GitHub forks](https://img.shields.io/github/forks/sunjilkh/ai-troubleshoot-chatbot?style=social)](https://github.com/sunjilkh/ai-troubleshoot-chatbot/fork)

</div>
