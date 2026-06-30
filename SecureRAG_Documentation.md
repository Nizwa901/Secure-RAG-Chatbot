# Project Documentation

## Secure RAG Chatbot

**Author:** Nizwa

**Technology:** Python, Flask, Cohere, ChromaDB, SQLite, WebSocket, JWT

**Type:** Full-Stack Secure AI Chatbot with Role-Based Access Control

---

## Overview

Secure RAG Chatbot is a full-stack AI-powered chatbot that allows users to upload documents and ask questions about them, with enterprise-grade security features built in. It demonstrates 11 web security concepts implemented in a single real-world project.

---

## Tech Stack

| Tool / Library | Purpose |
|----------------|---------|
| Python | Core programming language |
| Flask | Web framework |
| Flask-SocketIO | Real-time WebSocket communication |
| Flask-JWT-Extended | JWT-based authentication |
| Flask-Limiter | Rate limiting |
| Flask-CORS | Cross-origin request handling |
| Flask-WTF | CSRF protection |
| Cohere API | AI language model for answers |
| ChromaDB | Vector database for document storage |
| SQLite (`chatbot.db`) | User accounts and chat history |
| PyPDF2 | PDF text extraction |
| bleach | XSS input sanitization |
| python-dotenv | Secure API key management |

---

## Project Structure

```
Secure-RAG-Chatbot/
├── app.py              # Main Flask app — routes, WebSocket, security
├── auth.py             # Authentication routes — register and login
├── rag.py              # RAG system — upload, query, delete documents
├── database.py         # SQLite database setup
├── chatbot.db          # SQLite database file
├── chroma_db/          # ChromaDB persistent vector storage
├── uploads/            # Uploaded PDF and TXT files
├── templates/
│   ├── login.html      # Login page
│   ├── register.html   # Registration page
│   ├── chat.html       # Main chat interface
│   └── upload.html     # Document upload page
├── static/             # CSS and static assets
├── .env                # API keys (never upload)
├── .env.example        # Placeholder keys for reference
└── .gitignore
```

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                  Frontend (Browser)                  │
│       login.html / register.html / chat.html         │
│                    upload.html                       │
└──────────────────────┬──────────────────────────────┘
                       │ HTTP / WebSocket
┌──────────────────────▼──────────────────────────────┐
│               Flask Backend (app.py)                 │
│                                                      │
│  ┌─────────────┐  ┌──────────┐  ┌───────────────┐  │
│  │  auth.py    │  │  rag.py  │  │  database.py  │  │
│  │  (JWT Auth) │  │  (RAG)   │  │  (SQLite)     │  │
│  └─────────────┘  └──────────┘  └───────────────┘  │
└──────────────────────┬──────────────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
┌───────▼──────┐ ┌─────▼──────┐ ┌───▼────────────┐
│   SQLite DB  │ │  ChromaDB  │ │  Cohere API    │
│  (Users &    │ │ (Document  │ │  (AI Answers)  │
│   History)   │ │  Vectors)  │ │                │
└──────────────┘ └────────────┘ └────────────────┘
```

---

## How It Works

### RAG Pipeline

```
User asks a question
    ↓
Question sent to ChromaDB
    ↓
ChromaDB finds relevant chunks from uploaded documents
    ↓
Relevant chunks sent to Cohere as context
    ↓
Cohere generates answer based on context
    ↓
Answer + Source document name returned to user
```

### Document Processing

1. PDF files → text extracted using PyPDF2
2. TXT files → text read directly
3. Text split into 500 character chunks
4. Chunks stored in ChromaDB with filename as metadata
5. ChromaDB persisted to `./chroma_db` folder

### Authentication Flow

```
User enters username + password
    ↓
Server hashes password (SHA256)
    ↓
Checks database for matching user
    ↓
Creates JWT token with user_id, username, role, and CSRF token
    ↓
Token sent to browser → saved in localStorage
    ↓
Every request sends:
  - Authorization: Bearer <token>
  - X-CSRF-TOKEN: <csrf_token>
```

---

## Security Features

This project demonstrates **11 web security concepts**:

| # | Security Feature | Implementation |
|---|-----------------|----------------|
| 1 | Rate Limiting | Blocks users after 100 requests/hour |
| 2 | CORS | Controls which origins can access the API |
| 3 | SQL Injection Prevention | Parameterized queries using `?` placeholders |
| 4 | IP Firewall | Blocks blacklisted IPs before reaching routes |
| 5 | CSRF Protection | CSRF token extracted from JWT, sent with every request |
| 6 | XSS Protection | User input sanitized using `bleach` library |
| 7 | RESTful API Design | Proper HTTP methods and status codes |
| 8 | WebSocket | Real-time chat using Flask-SocketIO |
| 9 | Authentication (AuthN) | JWT-based login system |
| 10 | Authorization (AuthZ) | Role-based access control (Admin / User) |
| 11 | Secure API Keys | Stored in `.env`, excluded from Git |

---

## Role-Based Access Control

### Admin Role (First Registered User)
- Automatically assigned to the first registered user
- Can upload PDF and TXT documents
- Can delete documents
- Can chat with the bot
- Can view own chat history
- Sees document list with delete buttons and upload option

### User Role (All Subsequent Users)
- Can only chat with the bot
- Can view own chat history
- Sees document list in read-only mode
- Cannot upload or delete documents

---

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role     TEXT DEFAULT 'user'
);
```

### Chat History Table
```sql
CREATE TABLE chat_history (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id   INTEGER NOT NULL,
    message   TEXT NOT NULL,
    response  TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

---

## API Endpoints

### Authentication Routes

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/auth/register` | Register new user | No |
| POST | `/auth/login` | Login and get JWT token | No |

### Document Routes

| Method | Endpoint | Description | Role |
|--------|----------|-------------|------|
| POST | `/upload-doc` | Upload PDF or TXT file | Admin only |
| GET | `/documents` | List uploaded documents | All users |
| DELETE | `/delete-doc/<filename>` | Delete a document | Admin only |

### Chat Routes

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/history` | Get user's chat history | Yes |
| WS | `socket/message` | Send message via WebSocket | Yes |
| WS | `socket/response` | Receive bot response | Yes |

### Page Routes

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Login page |
| GET | `/register` | Register page |
| GET | `/chat` | Chat interface |
| GET | `/upload` | Upload page |

---

## WebSocket Events

| Event | Direction | Description |
|-------|-----------|-------------|
| `message` | Client → Server | User sends a question |
| `response` | Server → Client | Bot sends answer + source |

### Message Payload (Client → Server)
```json
{
    "message": "What is an operating system?",
    "token": "eyJhbGci...",
    "user_id": "1",
    "csrf_token": "bb9ca034-722c..."
}
```

### Response Payload (Server → Client)
```json
{
    "message": "An operating system is...",
    "sources": ["OPERATING SYSTEMS_1St module_.pdf"]
}
```

---

## UI Features

| Feature | Description |
|---------|-------------|
| Glassmorphism Design | Light frosted glass effect with blur |
| Split Layout | Documents panel (left) + Chat panel (right) |
| Role Tags | Admin shows 👑 Admin, User shows 👤 User |
| Source Citation | Bot answers show 📌 Source: filename |
| Typing Indicator | Shows "Bot is typing..." while waiting |
| Chat History Modal | Click History to see past conversations |
| Document Management | List, upload, and delete documents |
| Real-time Chat | Instant responses via WebSocket |

---

## Environment Variables

```
COHERE_API_KEY=your_cohere_api_key_here
SECRET_KEY=your_flask_secret_key_here
JWT_SECRET_KEY=your_jwt_secret_key_here
```

---

## Security Checklist

| Check | Status |
|-------|--------|
| Passwords hashed before storing | ✅ |
| JWT tokens used for authentication | ✅ |
| CSRF tokens sent with every request | ✅ |
| SQL parameterized queries used | ✅ |
| User input sanitized with bleach | ✅ |
| IP firewall implemented | ✅ |
| Rate limiting on all routes | ✅ |
| Role-based access control | ✅ |
| CORS configured | ✅ |
| API keys stored in .env file | ✅ |
| .env not committed to Git | ✅ |

---

## What Was Learned

- How to implement JWT authentication in a Flask application
- How to build role-based access control (Admin vs User)
- How to protect against common web attacks — SQL injection, XSS, CSRF
- How to implement real-time communication using WebSockets
- How to add rate limiting and IP firewall to a Flask app
- How to build a complete RAG pipeline inside a secure web app
- How to store and retrieve per-user chat history using SQLite
- How multiple security layers work together in a real application

---

*Documented on 15 June 2026*

*Built during AI Internship at Infobell IT Solutions Pvt Ltd*
