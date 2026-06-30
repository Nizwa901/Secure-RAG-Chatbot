# 🔒 Secure RAG Chatbot

A full-stack AI-powered chatbot that allows users to upload documents and ask questions about them, built with enterprise-grade security. This project demonstrates **11 web security concepts** implemented in a single real-world application.

> Built during AI Internship at Infobell IT Solutions Pvt Ltd

---

## 🛠️ Tech Stack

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
| SQLite | User accounts and chat history |
| PyPDF2 | PDF text extraction |
| bleach | XSS input sanitization |

---

## 📁 Project Structure

```
Secure-RAG-Chatbot/
├── app.py              # Main Flask app — routes, WebSocket, security
├── auth.py             # Authentication routes — register and login
├── rag.py              # RAG system — upload, query, delete documents
├── database.py         # SQLite database setup
├── templates/
│   ├── login.html
│   ├── register.html
│   ├── chat.html
│   └── upload.html
├── static/              # CSS and static assets
├── .env.example
└── .gitignore
```

> `chroma_db/`, `uploads/`, and `chatbot.db` are excluded — generated locally when you run the app.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                  Frontend (Browser)                  │
│       login.html / register.html / chat.html         │
│                    upload.html                       │
└──────────────────────┬──────────────────────────────┘
                       │ HTTP / WebSocket
┌──────────────────────▼──────────────────────────────┐
│               Flask Backend (app.py)                 │
│  ┌─────────────┐  ┌──────────┐  ┌───────────────┐  │
│  │  auth.py    │  │  rag.py  │  │  database.py  │  │
│  │  (JWT Auth) │  │  (RAG)   │  │  (SQLite)     │  │
│  └─────────────┘  └──────────┘  └───────────────┘  │
└──────────────────────┬──────────────────────────────┘
        ┌──────────────┼──────────────┐
┌───────▼──────┐ ┌─────▼──────┐ ┌───▼────────────┐
│   SQLite DB  │ │  ChromaDB  │ │  Cohere API    │
│  (Users &    │ │ (Document  │ │  (AI Answers)  │
│   History)   │ │  Vectors)  │ │                │
└──────────────┘ └────────────┘ └────────────────┘
```

---

## 🔀 How It Works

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
Every request sends:
  - Authorization: Bearer <token>
  - X-CSRF-TOKEN: <csrf_token>
```

---

## 🛡️ Security Features

This project demonstrates **11 web security concepts**:

| # | Feature | Implementation |
|---|---------|----------------|
| 1 | Rate Limiting | Blocks users after 100 requests/hour |
| 2 | CORS | Controls which origins can access the API |
| 3 | SQL Injection Prevention | Parameterized queries |
| 4 | IP Firewall | Blocks blacklisted IPs before reaching routes |
| 5 | CSRF Protection | CSRF token from JWT, sent with every request |
| 6 | XSS Protection | Input sanitized using `bleach` |
| 7 | RESTful API Design | Proper HTTP methods and status codes |
| 8 | WebSocket | Real-time chat using Flask-SocketIO |
| 9 | Authentication (AuthN) | JWT-based login system |
| 10 | Authorization (AuthZ) | Role-based access control (Admin/User) |
| 11 | Secure API Keys | Stored in `.env`, excluded from Git |

---

## 👥 Role-Based Access Control

### Admin (First Registered User)
- Upload and delete documents
- Chat with the bot
- View own chat history

### User (All Subsequent Users)
- Chat with the bot only
- View own chat history
- Read-only document list

---

## 🗄️ Database Schema

```sql
CREATE TABLE users (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role     TEXT DEFAULT 'user'
);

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

## 🔌 API Endpoints

### Authentication
| Method | Endpoint | Auth Required |
|--------|----------|---------------|
| POST | `/auth/register` | No |
| POST | `/auth/login` | No |

### Documents
| Method | Endpoint | Role |
|--------|----------|------|
| POST | `/upload-doc` | Admin only |
| GET | `/documents` | All users |
| DELETE | `/delete-doc/<filename>` | Admin only |

### Chat
| Method | Endpoint | Auth Required |
|--------|----------|---------------|
| GET | `/history` | Yes |
| WS | `socket/message` | Yes |
| WS | `socket/response` | Yes |

---

## ✨ UI Features

- Glassmorphism design with frosted glass effect
- Split layout — documents panel + chat panel
- Role tags: 👑 Admin / 👤 User
- Source citation on every answer: 📌 Source: filename
- Real-time typing indicator
- Chat history modal

---

## ▶️ How to Run

1. **Clone the repository**
   ```bash
   git clone https://github.com/Nizwa901/Secure-RAG-Chatbot.git
   cd Secure-RAG-Chatbot
   ```

2. **Install dependencies**
   ```bash
   pip install flask flask-socketio flask-jwt-extended flask-limiter flask-cors flask-wtf cohere chromadb pypdf2 bleach python-dotenv
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```
   Add your Cohere API key and secret keys to `.env`.

4. **Run the app**
   ```bash
   python app.py
   ```

---

## 🔐 Security Checklist

| Check | Status |
|-------|--------|
| Passwords hashed before storing | ✅ |
| JWT tokens for authentication | ✅ |
| CSRF tokens on every request | ✅ |
| SQL parameterized queries | ✅ |
| Input sanitized with bleach | ✅ |
| IP firewall implemented | ✅ |
| Rate limiting on all routes | ✅ |
| Role-based access control | ✅ |
| CORS configured | ✅ |
| API keys in .env (not committed) | ✅ |

---

## 👤 Author

**Nizwa KP**
B.Tech Computer Science Engineering (AI & ML)
APJ Abdul Kalam Technological University (KTU)