
// ======================================
// DOM ELEMENTS
// ======================================

const chatForm = document.getElementById("chat-form");
const messageInput = document.getElementById("message-input");
const sendButton = document.getElementById("send-btn");

const chatMessages = document.getElementById("chat-messages");
const newChatButton = document.getElementById("new-chat-btn");
const sessionList = document.getElementById("session-list");
const apiStatus = document.getElementById("api-status");


// ======================================
// APPLICATION STATE
// ======================================

let currentSessionId = null;
let sessions = [];

const API_BASE_URL = "";


// ======================================
// LOCAL STORAGE
// ======================================

function saveSessions() {

    localStorage.setItem(
        "gemini_sessions",
        JSON.stringify(sessions)
    );

    localStorage.setItem(
        "gemini_active_session",
        currentSessionId || ""
    );
}


function loadSessions() {

    try {

        sessions = JSON.parse(
            localStorage.getItem("gemini_sessions") || "[]"
        );

        if (!Array.isArray(sessions)) {
            sessions = [];
        }

    } catch (error) {

        sessions = [];

    }

    currentSessionId = localStorage.getItem(
        "gemini_active_session"
    );

}


// ======================================
// API REQUEST HELPER
// ======================================

async function apiRequest(endpoint, options = {}) {

    const response = await fetch(
        `${API_BASE_URL}${endpoint}`,
        {
            ...options,
            headers: {
                "Content-Type": "application/json",
                ...options.headers
            }
        }
    );

    const data = await response.json();

    if (!response.ok) {
        throw new Error(
            data.detail || "Something went wrong."
        );
    }

    return data;
}


// ======================================
// API STATUS
// ======================================

async function checkAPIStatus() {

    try {

        await apiRequest("/health");

        apiStatus.textContent = "API Connected";
        apiStatus.style.color = "green";

    } catch (error) {

        apiStatus.textContent = "API Disconnected";
        apiStatus.style.color = "red";

        console.error(error);
    }
}


// ======================================
// CREATE NEW SESSION
// ======================================

async function createNewSession() {

    try {

        const data = await apiRequest(
            "/sessions",
            {
                method: "POST"
            }
        );

        currentSessionId = data.session_id;

        sessions.push({
            id: currentSessionId,
            title: "New Conversation"
        });

        saveSessions();
        renderSessionList();
        clearChat();

    } catch (error) {

        showError(error.message);
    }
}


// ======================================
// DISPLAY SESSION LIST
// ======================================

function renderSessionList() {

    sessionList.innerHTML = "";

    sessions.forEach(session => {

        const sessionElement = document.createElement("div");

        sessionElement.className = "session-item";

        if (session.id === currentSessionId) {
            sessionElement.classList.add("active");
        }

        sessionElement.textContent = session.title;

        sessionElement.addEventListener("click", () => {
            switchSession(session.id);
        });

        sessionList.appendChild(sessionElement);
    });
}


// ======================================
// SWITCH SESSION
// ======================================

async function switchSession(sessionId) {

    currentSessionId = sessionId;

    saveSessions();
    renderSessionList();

    await loadConversationHistory(sessionId);
}


// ======================================
// LOAD CONVERSATION HISTORY
// ======================================

async function loadConversationHistory(sessionId) {

    clearChat();

    try {

        const data = await apiRequest(
            `/sessions/${sessionId}/history`
        );

        data.history.forEach(message => {

            const type =
                message.role === "user" ? "user" : "bot";

            addMessage(message.content, type);

        });

    } catch (error) {

        showError(error.message);
    }
}


// ======================================
// CLEAR CHAT DISPLAY
// ======================================

function clearChat() {

    chatMessages.innerHTML = "";

    const welcome = document.createElement("div");

    welcome.className = "welcome-screen";
    welcome.id = "welcome-screen";

    const heading = document.createElement("h1");

    heading.textContent = "Hello! How can I help you?";

    const paragraph = document.createElement("p");

    paragraph.textContent =
        "Ask me anything. I'm here to help you learn, explore and solve problems.";

    welcome.appendChild(heading);
    welcome.appendChild(paragraph);

    chatMessages.appendChild(welcome);
}


// ======================================
// DISPLAY MESSAGE
// ======================================

function addMessage(message, type) {

    const messageElement = document.createElement("div");

    messageElement.classList.add("message");

    if (type === "user") {

        messageElement.classList.add("user-message");

    } else {

        messageElement.classList.add("bot-message");

    }

    messageElement.textContent = message;

    const welcome = document.getElementById("welcome-screen");

    if (welcome) {
        welcome.remove();
    }

    chatMessages.appendChild(messageElement);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// ======================================
// DISPLAY ERROR
// ======================================

function showError(message) {

    addMessage(`Error: ${message}`, "bot");
}


// ======================================
// SEND MESSAGE
// ======================================

async function sendMessage(message) {

    if (!currentSessionId) {
        await createNewSession();
    }

    if (!currentSessionId) {
        return;
    }

    addMessage(message, "user");

    sendButton.disabled = true;
    messageInput.disabled = true;

    const loadingElement = document.createElement("div");

    loadingElement.className = "loading-message";
    loadingElement.textContent = "Gemini is thinking...";

    chatMessages.appendChild(loadingElement);

    try {

        const data = await apiRequest(
            "/chat",
            {
                method: "POST",
                body: JSON.stringify({
                    session_id: currentSessionId,
                    message: message
                })
            }
        );

        loadingElement.remove();

        addMessage(data.message, "bot");

        const currentSession = sessions.find(
            session => session.id === currentSessionId
        );

        if (
            currentSession &&
            currentSession.title === "New Conversation"
        ) {

            currentSession.title = message.substring(0, 25);

        }

        saveSessions();
        renderSessionList();

        console.log("Token usage:", data.usage);

    } catch (error) {

        loadingElement.remove();

        showError(error.message);

    } finally {

        sendButton.disabled = false;
        messageInput.disabled = false;
        messageInput.focus();
    }
}


// ======================================
// FORM SUBMISSION
// ======================================

chatForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    const message = messageInput.value.trim();

    if (!message) {
        return;
    }

    messageInput.value = "";
    messageInput.style.height = "auto";

    await sendMessage(message);
});


// ======================================
// NEW CHAT BUTTON
// ======================================

newChatButton.addEventListener("click", () => {

    createNewSession();
});


// ======================================
// AUTO RESIZE TEXTAREA
// ======================================

messageInput.addEventListener("input", () => {

    messageInput.style.height = "auto";

    messageInput.style.height =
        `${messageInput.scrollHeight}px`;
});


// ======================================
// APPLICATION INITIALIZATION
// ======================================

async function initializeApp() {

    await checkAPIStatus();

    loadSessions();

    renderSessionList();

    if (currentSessionId) {

        const existingSession = sessions.find(
            session => session.id === currentSessionId
        );

        if (existingSession) {

            await loadConversationHistory(currentSessionId);

            return;
        }
    }

    await createNewSession();
}


initializeApp();
