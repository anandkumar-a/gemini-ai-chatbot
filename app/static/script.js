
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

// Conversation search control (created dynamically to avoid changing index.html)
const sessionSearchInput = document.createElement("input");
sessionSearchInput.id = "session-search";
sessionSearchInput.type = "search";
sessionSearchInput.placeholder = "Search conversations...";
sessionSearchInput.setAttribute("aria-label", "Search conversations by title");
sessionSearchInput.setAttribute("autocomplete", "off");

const sessionSearchContainer = document.createElement("div");
sessionSearchContainer.className = "session-search-container";
sessionSearchContainer.appendChild(sessionSearchInput);

// Place the search field immediately above the saved conversation list.
sessionList.parentElement.insertBefore(sessionSearchContainer, sessionList);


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
        "gemini_active_session",
        currentSessionId || ""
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
// SESSION TIMESTAMP HELPERS
// ======================================

function formatSessionTimestamp(timestamp) {

    if (!timestamp) {
        return "No activity yet";
    }

    // SQLite CURRENT_TIMESTAMP is stored as UTC without a timezone suffix.
    let normalizedTimestamp = String(timestamp).trim();

    if (!/[zZ]|[+-]\d{2}:\d{2}$/.test(normalizedTimestamp)) {
        normalizedTimestamp = normalizedTimestamp.replace(" ", "T") + "Z";
    }

    const date = new Date(normalizedTimestamp);

    if (Number.isNaN(date.getTime())) {
        return "";
    }

    const now = new Date();

    const isSameDay =
        date.getFullYear() === now.getFullYear() &&
        date.getMonth() === now.getMonth() &&
        date.getDate() === now.getDate();

    const yesterday = new Date(now);
    yesterday.setDate(now.getDate() - 1);

    const isYesterday =
        date.getFullYear() === yesterday.getFullYear() &&
        date.getMonth() === yesterday.getMonth() &&
        date.getDate() === yesterday.getDate();

    const timeText = new Intl.DateTimeFormat(undefined, {
        hour: "numeric",
        minute: "2-digit"
    }).format(date);

    if (isSameDay) {
        return `Today, ${timeText}`;
    }

    if (isYesterday) {
        return `Yesterday, ${timeText}`;
    }

    const dateOptions = {
        month: "short",
        day: "numeric"
    };

    if (date.getFullYear() !== now.getFullYear()) {
        dateOptions.year = "numeric";
    }

    const dateText = new Intl.DateTimeFormat(undefined, dateOptions).format(date);

    return `${dateText}, ${timeText}`;
}


function mapSessionsFromAPI(apiSessions) {

    return apiSessions.map(session => ({
        id: session.session_id,
        title: session.title,
        created_at: session.created_at,
        updated_at: session.updated_at
    }));
}


async function refreshSessionsFromAPI() {

    const data = await apiRequest("/sessions");

    sessions = mapSessionsFromAPI(data.sessions);

    renderSessionList();

    return sessions;
}


// ======================================
// LOAD SESSIONS FROM SQLITE
// ======================================

async function loadSessionsFromAPI() {

    try {

        await refreshSessionsFromAPI();

        // Restore previously selected session

        const savedSessionId = localStorage.getItem(
            "gemini_active_session"
        );

        const savedSessionExists = sessions.some(
            session => session.id === savedSessionId
        );

        if (savedSessionExists) {

            currentSessionId = savedSessionId;

        } else if (sessions.length > 0) {

            currentSessionId = sessions[0].id;

        } else {

            currentSessionId = null;

        }

        return true;

    } catch (error) {

        console.error(
            "Failed to load saved sessions:",
            error
        );

        showError(
            "Unable to load saved conversations."
        );

        return false;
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

        // Retrieve the newly created session with its SQLite timestamps.
        await refreshSessionsFromAPI();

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

    const searchTerm = sessionSearchInput.value.trim().toLocaleLowerCase();

    const filteredSessions = sessions.filter(session =>
        (session.title || "New Conversation")
            .toLocaleLowerCase()
            .includes(searchTerm)
    );

    if (filteredSessions.length === 0) {

        const emptyMessage = document.createElement("p");
        emptyMessage.className = "session-search-empty";
        emptyMessage.textContent = searchTerm
            ? "No conversations found."
            : "No conversations yet.";

        sessionList.appendChild(emptyMessage);
        return;
    }

    filteredSessions.forEach(session => {

        // Create session row

        const sessionRow = document.createElement("div");

        sessionRow.className = "session-item-row";

        if (session.id === currentSessionId) {

            sessionRow.classList.add("active");

        }

        // Create clickable session content

        const sessionElement = document.createElement("div");

        sessionElement.className = "session-item";

        sessionElement.tabIndex = 0;
        sessionElement.setAttribute("role", "button");

        sessionElement.setAttribute(
            "aria-label",
            `Open conversation: ${session.title}. Last updated: ${formatSessionTimestamp(session.updated_at)}`
        );

        // Conversation title
        const titleElement = document.createElement("div");

        titleElement.className = "session-title";
        titleElement.textContent = session.title || "New Conversation";

        // Last updated timestamp
        const timestampElement = document.createElement("div");

        timestampElement.className = "session-timestamp";
        timestampElement.textContent = formatSessionTimestamp(session.updated_at);

        sessionElement.appendChild(titleElement);
        sessionElement.appendChild(timestampElement);

        sessionElement.addEventListener("click", () => {

            switchSession(session.id);

        });

        sessionElement.addEventListener("keydown", event => {

            if (
                event.key === "Enter" ||
                event.key === " "
            ) {

                event.preventDefault();

                switchSession(session.id);

            }

        });

        // Create delete button

        const deleteButton = document.createElement("button");

        deleteButton.className = "delete-session-btn";

        deleteButton.textContent = "×";

        deleteButton.type = "button";

        deleteButton.title = "Delete conversation";

        deleteButton.setAttribute(
            "aria-label",
            `Delete conversation: ${session.title}`
        );

        deleteButton.addEventListener("click", event => {

            event.stopPropagation();

            deleteSession(session.id);

        });

        // Add elements to row

        sessionRow.appendChild(sessionElement);

        sessionRow.appendChild(deleteButton);

        sessionList.appendChild(sessionRow);

    });
}


// ======================================
// SWITCH SESSION
// ======================================

async function switchSession(sessionId) {

    if (sessionId === currentSessionId) {
        return;
    }

    currentSessionId = sessionId;

    saveSessions();

    renderSessionList();

    await loadConversationHistory(sessionId);
}


// ======================================
// DELETE SAVED SESSION
// ======================================

async function deleteSession(sessionId) {

    const session = sessions.find(
        item => item.id === sessionId
    );

    if (!session) {
        return;
    }

    // Ask for confirmation

    const confirmed = window.confirm(
        `Are you sure you want to delete "${session.title}"?\n\nThis will permanently delete the conversation.`
    );

    if (!confirmed) {
        return;
    }

    try {

        // Delete session from SQLite

        await apiRequest(
            `/sessions/${sessionId}`,
            {
                method: "DELETE"
            }
        );

        console.log(
            "Session deleted successfully:",
            sessionId
        );

        // Remove session from frontend state

        sessions = sessions.filter(
            item => item.id !== sessionId
        );

        // Check whether the deleted session was active

        if (currentSessionId === sessionId) {

            if (sessions.length > 0) {

                // Select the most recently updated remaining session

                currentSessionId = sessions[0].id;

                saveSessions();

                renderSessionList();

                await loadConversationHistory(
                    currentSessionId
                );

            } else {

                // No sessions remain

                currentSessionId = null;

                saveSessions();

                renderSessionList();

                clearChat();

                // Create a fresh conversation

                await createNewSession();

            }

        } else {

            // Deleted session was not active

            saveSessions();

            renderSessionList();

        }

    } catch (error) {

        console.error(
            "Failed to delete session:",
            error
        );

        showError(
            `Unable to delete conversation: ${error.message}`
        );

    }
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

    const sessionId = currentSessionId;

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

                    session_id: sessionId,
                    message: message

                })
            }
        );

        loadingElement.remove();

        addMessage(data.message, "bot");

        // Refresh sessions from SQLite

        await refreshSessionsFromAPI();

        saveSessions();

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
// ENTER KEY SUBMISSION
// ======================================

messageInput.addEventListener("keydown", (event) => {

    if (
        event.key === "Enter" &&
        !event.shiftKey
    ) {

        event.preventDefault();

        if (!sendButton.disabled) {

            chatForm.requestSubmit();

        }

    }

});


// ======================================
// SEARCH CONVERSATIONS
// ======================================

sessionSearchInput.addEventListener("input", () => {

    renderSessionList();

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

    const loaded = await loadSessionsFromAPI();

    if (!loaded) {

        return;

    }

    renderSessionList();

    if (currentSessionId) {

        await loadConversationHistory(currentSessionId);

    } else {

        await createNewSession();

    }
}


// ======================================
// START APPLICATION
// ======================================

initializeApp();
