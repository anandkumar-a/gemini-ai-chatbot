
// ======================================
// 1. DOM ELEMENTS
// ======================================

const chatForm = document.getElementById("chat-form");
const messageInput = document.getElementById("message-input");
const sendButton = document.getElementById("send-btn");

const chatMessages = document.getElementById("chat-messages");

const newChatButton = document.getElementById("new-chat-btn");
const sessionList = document.getElementById("session-list");
const apiStatus = document.getElementById("api-status");


// ======================================
// 2. APPLICATION STATE
// ======================================

let currentSessionId = null;
let sessions = [];
let isSending = false;

const API_BASE_URL = "";


// ======================================
// 3. API REQUEST HELPER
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

    const contentType =
        response.headers.get("content-type") || "";

    let data;

    if (contentType.includes("application/json")) {

        data = await response.json();

    } else {

        data = await response.text();

    }

    if (!response.ok) {

        const errorMessage =
            typeof data === "object"
                ? data.detail || data.message
                : data;

        throw new Error(
            errorMessage || `Request failed: ${response.status}`
        );
    }

    return data;
}


// ======================================
// 4. CHECK API STATUS
// ======================================

async function checkAPIStatus() {

    try {

        await apiRequest("/health");

        apiStatus.textContent = "API Connected";
        apiStatus.style.color = "#16a34a";

    } catch (error) {

        apiStatus.textContent = "API Disconnected";
        apiStatus.style.color = "#dc2626";

        console.error("API health check failed:", error);
    }
}


// ======================================
// 5. CREATE NEW SESSION
// ======================================

async function createNewSession() {

    try {

        const data = await apiRequest(
            "/sessions",
            {
                method: "POST"
            }
        );

        if (!data.session_id) {
            throw new Error("Session ID was not returned by the API.");
        }

        currentSessionId = data.session_id;

        sessions.push({
            id: currentSessionId,
            title: "New Conversation",
            messages: []
        });

        renderSessionList();
        clearChat();

        return true;

    } catch (error) {

        console.error("Session creation failed:", error);

        showError(error.message);

        return false;
    }
}


// ======================================
// 6. RENDER SESSION LIST
// ======================================

function renderSessionList() {

    sessionList.innerHTML = "";

    sessions.forEach(session => {

        const sessionElement =
            document.createElement("div");

        sessionElement.className = "session-item";

        if (session.id === currentSessionId) {
            sessionElement.classList.add("active");
        }

        sessionElement.textContent = session.title;

        sessionElement.addEventListener("click", () => {

            if (!isSending) {
                switchSession(session.id);
            }

        });

        sessionList.appendChild(sessionElement);
    });
}


// ======================================
// 7. SWITCH SESSION
// ======================================

function switchSession(sessionId) {

    const selectedSession = sessions.find(
        session => session.id === sessionId
    );

    if (!selectedSession) {
        return;
    }

    currentSessionId = sessionId;

    clearChat();

    selectedSession.messages.forEach(message => {

        addMessage(message.content, message.type, false);

    });

    renderSessionList();
}


// ======================================
// 8. CLEAR CHAT DISPLAY
// ======================================

function clearChat() {

    chatMessages.innerHTML = "";

    const welcome = document.createElement("div");

    welcome.className = "welcome-screen";
    welcome.id = "welcome-screen";

    const heading = document.createElement("h1");

    heading.textContent =
        "Hello! How can I help you?";

    const paragraph = document.createElement("p");

    paragraph.textContent =
        "Ask me anything. I'm here to help you learn, explore and solve problems.";

    welcome.appendChild(heading);
    welcome.appendChild(paragraph);

    chatMessages.appendChild(welcome);
}


// ======================================
// 9. ADD MESSAGE TO CHAT
// ======================================

function addMessage(message, type, save = true) {

    const messageElement =
        document.createElement("div");

    messageElement.classList.add("message");

    if (type === "user") {

        messageElement.classList.add("user-message");

    } else {

        messageElement.classList.add("bot-message");

    }

    messageElement.textContent = message;

    const welcome =
        document.getElementById("welcome-screen");

    if (welcome) {
        welcome.remove();
    }

    chatMessages.appendChild(messageElement);

    chatMessages.scrollTop =
        chatMessages.scrollHeight;

    if (save && currentSessionId) {

        const session = sessions.find(
            item => item.id === currentSessionId
        );

        if (session) {

            session.messages.push({
                type: type,
                content: message
            });

        }
    }

    return messageElement;
}


// ======================================
// 10. DISPLAY ERROR
// ======================================

function showError(message) {

    addMessage(
        `Error: ${message}`,
        "bot"
    );
}


// ======================================
// 11. LOADING INDICATOR
// ======================================

function createLoadingIndicator() {

    const loadingElement =
        document.createElement("div");

    loadingElement.className = "loading-message";

    loadingElement.textContent =
        "Gemini is thinking...";

    chatMessages.appendChild(loadingElement);

    chatMessages.scrollTop =
        chatMessages.scrollHeight;

    return loadingElement;
}


// ======================================
// 12. UPDATE SESSION TITLE
// ======================================

function updateSessionTitle(message) {

    const session = sessions.find(
        item => item.id === currentSessionId
    );

    if (
        session &&
        session.title === "New Conversation"
    ) {

        session.title = message.substring(0, 25);

        renderSessionList();
    }
}


// ======================================
// 13. SEND MESSAGE TO FASTAPI
// ======================================

async function sendMessage(message) {

    if (isSending || !message.trim()) {
        return;
    }

    isSending = true;

    sendButton.disabled = true;
    messageInput.disabled = true;

    let loadingElement = null;

    try {

        // Create a session if one does not exist.

        if (!currentSessionId) {

            const created = await createNewSession();

            if (!created) {
                return;
            }
        }

        // Display user message.

        addMessage(message, "user");

        // Show loading indicator.

        loadingElement = createLoadingIndicator();

        // Send JSON request to FastAPI.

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

        // Remove loading indicator.

        loadingElement.remove();
        loadingElement = null;

        // Validate Gemini response.

        if (
            !data.message ||
            typeof data.message !== "string" ||
            !data.message.trim()
        ) {

            throw new Error(
                "The API returned an empty message. Check the backend response."
            );
        }

        // Display Gemini response.

        addMessage(data.message, "bot");

        // Update conversation title.

        updateSessionTitle(message);

        // Log token usage.

        if (data.usage) {

            console.log(
                "Token usage:",
                data.usage
            );

        }

    } catch (error) {

        if (loadingElement) {
            loadingElement.remove();
        }

        showError(error.message);

        console.error(
            "Chat request failed:",
            error
        );

    } finally {

        isSending = false;

        sendButton.disabled = false;
        messageInput.disabled = false;

        messageInput.focus();
    }
}


// ======================================
// 14. FORM SUBMISSION
// ======================================

chatForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    const message = messageInput.value.trim();

    if (!message || isSending) {
        return;
    }

    messageInput.value = "";

    messageInput.style.height = "auto";

    await sendMessage(message);
});


// ======================================
// 15. NEW CHAT BUTTON
// ======================================

newChatButton.addEventListener("click", async () => {

    if (isSending) {
        return;
    }

    await createNewSession();
});


// ======================================
// 16. AUTO-RESIZE TEXTAREA
// ======================================

messageInput.addEventListener("input", () => {

    messageInput.style.height = "auto";

    messageInput.style.height =
        `${Math.min(messageInput.scrollHeight, 150)}px`;
});


// ======================================
// 17. KEYBOARD SHORTCUTS
// ======================================

// Enter       = Send message
// Shift + Enter = New line

messageInput.addEventListener("keydown", (event) => {

    if (
        event.key === "Enter" &&
        !event.shiftKey &&
        !event.isComposing
    ) {

        event.preventDefault();

        chatForm.requestSubmit();
    }
});


// ======================================
// 18. APPLICATION INITIALIZATION
// ======================================

async function initializeApp() {

    console.log("Initializing Gemini AI Chatbot...");

    await checkAPIStatus();

    await createNewSession();

    console.log("Gemini AI Chatbot initialized.");

}


// ======================================
// 19. START APPLICATION
// ======================================

initializeApp();
