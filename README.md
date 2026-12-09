# Gemini AI Chatbot

An AI-powered conversational chatbot built using **Python, Google Gemini API, FastAPI, and SQLite**. This project provides an interactive web-based chat application with conversation persistence, session management, streaming responses, token tracking, and automated error handling.

**Live Demo:** [Gemini AI Chatbot](https://gemini-ai-chatbot-7gid.onrender.com)

**GitHub Repository:** [anandkumar-a/gemini-ai-chatbot](https://github.com/anandkumar-a/gemini-ai-chatbot)

---

## 🚀 Project Overview

Gemini AI Chatbot is a full-stack AI-powered conversational application that integrates Google's Gemini model with a Python-based backend.

The application allows users to interact with an AI assistant through a web interface while maintaining conversation history using SQLite.

It incorporates practical application development concepts, including REST API development, database persistence, streaming responses, session management, retry mechanisms, token tracking, logging, and automated testing.

## ✨ Features

### AI Conversation
- **Gemini Integration:** Generate AI-powered responses using Google's Gemini model.
- **Streaming Responses:** Receive responses progressively through streaming.
- **Prompt Engineering:** Configure system instructions for chatbot behavior.
- **Conversation Context:** Maintain conversational history across messages.

### Conversation Management
- **Multiple Sessions:** Create and manage independent conversations.
- **Persistent Storage:** Store messages and sessions using SQLite.
- **Automatic Titles:** Generate conversation titles automatically.
- **Session Search:** Search through saved conversations.
- **Pin and Archive:** Organize conversations using session management controls.
- **Conversation History:** Retrieve previous messages and conversations.

### Backend and Reliability
- **FastAPI Backend:** Provide REST APIs for chatbot operations.
- **Token Tracking:** Monitor prompt, response, and total token usage.
- **Error Handling:** Handle API failures and unexpected exceptions.
- **Retry Mechanism:** Retry eligible failed API requests.
- **Logging:** Maintain application logs for debugging and monitoring.
- **Configuration Management:** Manage application settings using environment variables.

### Testing and Deployment
- **Automated Testing:** Validate application functionality using Pytest.
- **API Testing:** Test endpoints, sessions, and conversation operations.
- **Cloud Deployment:** Deploy the application using Render.

## 🛠️ Technology Stack

| Category | Technology |
|---|---|
| Programming Language | Python |
| AI Model | Google Gemini 3.5 Flash Lite |
| AI Integration | Google GenAI SDK |
| Backend Framework | FastAPI |
| ASGI Server | Uvicorn |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| Configuration | Python dotenv |
| Testing | Pytest |
| Version Control | Git and GitHub |
| Deployment | Render |

## 🏗️ Application Architecture

```text
                 USER
                   |
                   v
          Web Chat Interface
          HTML / CSS / JavaScript
                   |
                   v
             FastAPI Backend
                   |
          +--------+--------+
          |                 |
          v                 v
    Gemini Service     Session Management
          |                 |
          v                 v
      Gemini API       SQLite Database
          |                 |
          v                 v
    AI Response       Messages / Sessions
          |
          v
     Frontend Response
```

## 🔄 Application Workflow

1. The user enters a message through the web interface.
2. JavaScript sends the request to the FastAPI backend.
3. The backend validates the request and session.
4. The Gemini service processes the prompt and communicates with the Gemini API.
5. Gemini generates the response.
6. The backend tracks token usage and handles the response.
7. User messages and AI responses are stored in SQLite.
8. The frontend displays the generated response.
9. Previous conversations can be retrieved and managed through the interface.

## 📂 Project Structure

```text
gemini-ai-chatbot/
│
├── app/
│   ├── api/
│   │   └── main.py
│   │
│   ├── cli/
│   │   └── main.py
│   │
│   ├── config/
│   │   ├── logging_config.py
│   │   └── settings.py
│   │
│   ├── core/
│   │   ├── conversation.py
│   │   └── token_tracker.py
│   │
│   ├── database/
│   │   ├── database.py
│   │   ├── message_repository.py
│   │   └── session_repository.py
│   │
│   ├── prompts/
│   │   └── system_prompt.py
│   │
│   ├── services/
│   │   ├── error_handler.py
│   │   ├── gemini_service.py
│   │   ├── llm_client.py
│   │   └── retry_handler.py
│   │
│   └── static/
│       ├── index.html
│       ├── script.js
│       ├── style.css
│       └── favicon.ico
│
├── tests/
│   ├── test_api.py
│   ├── test_conversation_persistence.py
│   ├── test_error_handler.py
│   ├── test_message_repository.py
│   ├── test_session_repository.py
│   └── ...
│
├── data/
│   └── chatbot.db
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/anandkumar-a/gemini-ai-chatbot.git
```

### 2. Navigate to the Project Directory

```bash
cd gemini-ai-chatbot
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

For macOS/Linux:

```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root directory.

Add the following configuration:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
TEMPERATURE=0.7
MAX_OUTPUT_TOKENS=1024
REQUEST_TIMEOUT=30
```

Replace `your_gemini_api_key` with your Google Gemini API key.

**Security:** Never commit your `.env` file or expose your API key publicly.

### 6. Run the Application

```bash
python -m uvicorn app.api.main:app --reload
```

### 7. Access the Application

Open your browser:

```text
http://127.0.0.1:8000
```

FastAPI API documentation is available at:

```text
http://127.0.0.1:8000/docs
```

## 🧪 Automated Testing

The project uses **Pytest** for automated testing.

Run the complete test suite:

```bash
pytest -v
```

### Current Testing Results

| Metric | Result |
|---|---:|
| Total Tests | 30 |
| Passed | 30 |
| Failed | 0 |
| Execution Time | 6.42 seconds |

### Testing Coverage

- API endpoint validation.
- Chat functionality and session management.
- Session isolation and conversation history.
- SQLite conversation persistence.
- Message and session repositories.
- Gemini API error handling.
- Timeout and network exception handling.

All 30 tests passed in the latest recorded full test run.

## ☁️ Deployment

The application is deployed using **Render**.

**Live Application:** [https://gemini-ai-chatbot-7gid.onrender.com](https://gemini-ai-chatbot-7gid.onrender.com)

Deployment configuration:

- Hosting Platform: Render
- Service Type: Web Service
- Framework: FastAPI
- Server: Uvicorn
- Deployment Source: GitHub
- Instance: Free Tier

**Deployment Considerations:**

- The free service may sleep after periods of inactivity.
- The first request after inactivity may take additional time.
- SQLite uses the free service's temporary filesystem.
- Conversation data is not guaranteed to survive service restarts or redeployments.

## 🔐 Security Considerations

- API keys are managed through environment variables.
- Sensitive configuration files are excluded from version control.
- Error handling is implemented for API failures.
- Application settings are centrally managed.
- API credentials should never be exposed in public repositories.

## 🔮 Future Enhancements

Potential improvements for future versions:

- User authentication and personalized accounts.
- Conversation export functionality.
- File uploads and document-based conversations.
- Production-grade persistent database storage.
- Enhanced monitoring and application analytics.
- Improved deployment scalability.

## 👨‍💻 Developer

**Anand Kumar A**

M.Sc. Data Science and Business Analysis

- **GitHub:** [anandkumar-a](https://github.com/anandkumar-a)
- **LinkedIn:** [ak-anandkumar](https://linkedin.com/in/ak-anandkumar/)

## 📄 License

This project is developed for educational and portfolio purposes. No separate open-source license has been specified.