# Gemini AI Chatbot

An AI-powered conversational chatbot built using **Google Gemini API,
Python, FastAPI, and SQLite**. The application provides an interactive
web-based chat interface with persistent conversation history, saved
sessions, automatic chat titles, and session search.

## 🚀 Project Overview

The Gemini AI Chatbot provides an intelligent conversational experience
through Google's Gemini model. It supports real-time interactions,
conversation management, and persistent storage, allowing users to
revisit previous conversations.

The project integrates a Python backend with a responsive frontend to
deliver a complete AI chatbot application.

## ✨ Features

-   **AI-Powered Conversations:** Interact with Google's Gemini model.
-   **Web-Based Chat Interface:** Clean and user-friendly chatbot
    interface.
-   **FastAPI Backend:** Handles API requests and chatbot operations.
-   **Session Management:** Create and manage multiple chat sessions.
-   **Persistent Chat History:** Store conversations using SQLite.
-   **Saved Sessions:** Access previously created conversations.
-   **Automatic Chat Titles:** Generate titles for conversations
    automatically.
-   **Session Search:** Search through saved conversations.
-   **Token Tracking:** Track token usage during interactions.
-   **Error Handling:** Handle API errors and unexpected failures.
-   **Retry Mechanism:** Retry failed API requests.
-   **Logging:** Maintain application logs for monitoring and debugging.
-   **Environment Configuration:** Manage API keys and application
    settings securely.

## 🛠️ Tech Stack

  Category               Technology
  ---------------------- ------------------------------
  Programming Language   Python
  AI Model               Google Gemini 3.5 Flash Lite
  AI Integration         Google GenAI SDK
  Backend Framework      FastAPI
  ASGI Server            Uvicorn
  Database               SQLite
  Frontend               HTML, CSS, JavaScript
  Configuration          Python dotenv
  API Testing            Pytest
  Version Control        Git & GitHub

## 🏗️ Application Workflow

1.  The user enters a message through the web interface.
2.  The frontend sends the request to the FastAPI backend.
3.  The backend processes the request and communicates with the Gemini
    API.
4.  Gemini generates an AI-powered response.
5.  The backend returns the response to the frontend.
6.  User messages and AI responses are stored in SQLite.
7.  Saved conversations can be retrieved and managed through the
    interface.

## 📂 Project Structure

``` text
gemini-ai-chatbot/
│
├── app/
│   ├── api/
│   │   └── main.py
│   └── ...                 # AI integration and application modules
│
├── static/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── data/
│   └── chatbot.db
│
├── tests/
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

> Update this structure if your repository uses different file or folder
> names.

## ⚙️ Installation and Setup

### 1. Clone the Repository

``` bash
git clone https://github.com/anandkumar-a/gemini-ai-chatbot.git
```

### 2. Navigate to the Project Directory

``` bash
cd gemini-ai-chatbot
```

### 3. Create a Virtual Environment

``` bash
python -m venv venv
```

Activate the virtual environment on Windows PowerShell:

``` powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

``` bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root directory:

``` env
GEMINI_API_KEY=your_gemini_api_key
MODEL_NAME=gemini-3.5-flash-lite
TEMPERATURE=0.7
MAX_OUTPUT_TOKENS=1024
TIMEOUT=30
```

Replace `your_gemini_api_key` with your own Google Gemini API key. Keep
`.env` out of version control; never publish your API key.

### 6. Run the Application

``` bash
python -m uvicorn app.api.main:app --reload
```

### 7. Open the Application

Visit the following address in your browser:

``` text
http://127.0.0.1:8000
```

## 🧪 Testing

Run the project tests using:

``` bash
pytest
```

The project includes API tests for backend functionality, including
conversation and session-history operations.

## 🔐 Security Considerations

-   API keys are managed through environment variables.
-   Sensitive configuration details should be excluded from version
    control.
-   Error handling is implemented for API failures.
-   SQLite provides persistent local conversation storage.

## 🔮 Future Enhancements

-   Streaming AI responses.
-   Markdown rendering and code syntax highlighting.
-   Conversation export functionality.
-   Chat deletion and additional session-management controls.
-   File uploads and document-based conversations.
-   User authentication and personalized chat history.
-   Cloud deployment.

## 👨‍💻 Developer

**Anand Kumar A**

M.Sc. Data Science and Business Analysis

-   **GitHub:** [anandkumar-a](https://github.com/anandkumar-a)
-   **LinkedIn:**
    [ak-anandkumar](https://linkedin.com/in/ak-anandkumar/)

## 📄 License

This project is developed for educational and portfolio purposes.
