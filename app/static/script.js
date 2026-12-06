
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
// CONVERSATION SEARCH
// ======================================

const sessionSearchInput = document.createElement("input");

sessionSearchInput.id = "session-search";
sessionSearchInput.type = "search";
sessionSearchInput.placeholder = "Search conversations...";
sessionSearchInput.setAttribute(
    "aria-label",
    "Search conversations by title"
);
sessionSearchInput.setAttribute("autocomplete", "off");

const sessionSearchContainer = document.createElement("div");
sessionSearchContainer.className = "session-search-container";
sessionSearchContainer.appendChild(sessionSearchInput);

// Place search above the active conversation list.
sessionList.parentElement.insertBefore(
    sessionSearchContainer,
    sessionList
);


// ======================================
// ARCHIVED CONVERSATIONS SECTION
// ======================================

const archivedSection = document.createElement("div");
archivedSection.className = "archived-section";

const archivedToggle = document.createElement("button");
archivedToggle.type = "button";
archivedToggle.className = "archived-toggle";
archivedToggle.setAttribute("aria-expanded", "true");

const archivedToggleLabel = document.createElement("span");
archivedToggleLabel.className = "archived-toggle-label";
archivedToggleLabel.textContent = "Archived Conversations";

const archivedCount = document.createElement("span");
archivedCount.className = "archived-count";
archivedCount.textContent = "0";

const archivedChevron = document.createElement("span");
archivedChevron.className = "archived-chevron";
archivedChevron.textContent = "⌄";
archivedChevron.setAttribute("aria-hidden", "true");

archivedToggle.appendChild(archivedToggleLabel);
archivedToggle.appendChild(archivedCount);
archivedToggle.appendChild(archivedChevron);

const archivedSessionList = document.createElement("div");
archivedSessionList.id = "archived-session-list";
archivedSessionList.className = "archived-session-list";

archivedSection.appendChild(archivedToggle);
archivedSection.appendChild(archivedSessionList);

// Place archived conversations below the active conversation list.
sessionList.parentElement.insertBefore(
    archivedSection,
    sessionList.nextSibling
);

archivedToggle.addEventListener("click", () => {

    const isExpanded =
        archivedToggle.getAttribute("aria-expanded") === "true";

    archivedToggle.setAttribute(
        "aria-expanded",
        String(!isExpanded)
    );

    archivedSessionList.classList.toggle(
        "collapsed",
        isExpanded
    );

});


// ======================================
// APPLICATION STATE
// ======================================

let currentSessionId = null;

let sessions = [];
let archivedSessions = [];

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

        normalizedTimestamp =
            normalizedTimestamp.replace(" ", "T") + "Z";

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

    const dateText = new Intl.DateTimeFormat(
        undefined,
        dateOptions
    ).format(date);

    return `${dateText}, ${timeText}`;

}


// ======================================
// MAP API SESSIONS
// ======================================

function mapSessionsFromAPI(apiSessions) {

    return apiSessions.map(session => ({

        id: session.session_id,
        title: session.title,
        created_at: session.created_at,
        updated_at: session.updated_at,
        pinned: Boolean(session.pinned),
        archived: Boolean(session.archived)

    }));

}


// ======================================
// FIND SESSION IN EITHER LIST
// ======================================

function findSession(sessionId) {

    return (
        sessions.find(session => session.id === sessionId) ||
        archivedSessions.find(session => session.id === sessionId)
    );

}


// ======================================
// REFRESH ACTIVE AND ARCHIVED SESSIONS
// ======================================

async function refreshSessionsFromAPI() {

    const [activeData, archivedData] = await Promise.all([

        apiRequest("/sessions"),

        apiRequest("/sessions/archived")

    ]);

    sessions = mapSessionsFromAPI(activeData.sessions || []);

    archivedSessions = mapSessionsFromAPI(
        archivedData.sessions || []
    );

    renderSessionList();

    return sessions;

}


// ======================================
// LOAD SESSIONS FROM SQLITE
// ======================================

async function loadSessionsFromAPI() {

    try {

        await refreshSessionsFromAPI();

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

        saveSessions();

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

        await refreshSessionsFromAPI();

        saveSessions();

        clearChat();

    } catch (error) {

        showError(error.message);

    }

}


// ======================================
// CLOSE SESSION MENUS
// ======================================

function closeSessionMenus(exceptMenu = null) {

    document.querySelectorAll(
        ".session-actions-menu.open"
    ).forEach(menu => {

        if (menu !== exceptMenu) {

            menu.classList.remove("open");

            const wrapper = menu.parentElement;

            const trigger = wrapper
                ? wrapper.querySelector(".session-actions-trigger")
                : null;

            if (trigger) {
                trigger.setAttribute("aria-expanded", "false");
            }

        }

    });

}


// ======================================
// CREATE MENU ITEM
// ======================================

function createSessionMenuItem(label, action, options = {}) {

    const item = document.createElement("button");

    item.type = "button";
    item.className = "session-menu-item";

    if (options.danger) {
        item.classList.add("danger");
    }

    item.textContent = label;

    item.addEventListener("click", event => {

        event.stopPropagation();

        closeSessionMenus();

        action();

    });

    return item;

}


// ======================================
// CREATE SESSION ROW
// ======================================

function createSessionRow(session, isArchived = false) {

    const sessionRow = document.createElement("div");

    sessionRow.className = "session-item-row";

    if (!isArchived && session.id === currentSessionId) {
        sessionRow.classList.add("active");
    }


    // Conversation title area

    const sessionElement = document.createElement("div");

    sessionElement.className = "session-item";
    sessionElement.tabIndex = 0;
    sessionElement.setAttribute("role", "button");

    const title = session.title || "New Conversation";

    sessionElement.setAttribute(
        "aria-label",
        `Open conversation: ${title}. Last updated: ${formatSessionTimestamp(session.updated_at)}`
    );


    // Title line

    const titleLine = document.createElement("div");
    titleLine.className = "session-title-line";

    const titleElement = document.createElement("div");

    titleElement.className = "session-title";
    titleElement.textContent = title;

    titleLine.appendChild(titleElement);


    // Pinned indicator

    if (session.pinned) {

        const pinnedIndicator = document.createElement("span");

        pinnedIndicator.className = "session-pinned-indicator";
        pinnedIndicator.textContent = "●";
        pinnedIndicator.title = "Pinned conversation";
        pinnedIndicator.setAttribute("aria-label", "Pinned");

        titleLine.appendChild(pinnedIndicator);

    }


    // Timestamp

    const timestampElement = document.createElement("div");

    timestampElement.className = "session-timestamp";

    timestampElement.textContent = formatSessionTimestamp(
        session.updated_at
    );

    sessionElement.appendChild(titleLine);
    sessionElement.appendChild(timestampElement);


    // Open conversation

    sessionElement.addEventListener("click", () => {

        if (isArchived) {
            return;
        }

        closeSessionMenus();

        switchSession(session.id);

    });

    sessionElement.addEventListener("keydown", event => {

        if (event.key === "Enter" || event.key === " ") {

            event.preventDefault();

            if (isArchived) {
                return;
            }

            closeSessionMenus();

            switchSession(session.id);

        }

    });


    // Three-dot action menu

    const menuWrapper = document.createElement("div");

    menuWrapper.className = "session-actions";

    const menuTrigger = document.createElement("button");

    menuTrigger.type = "button";
    menuTrigger.className = "session-actions-trigger";
    menuTrigger.textContent = "⋮";
    menuTrigger.title = "Conversation options";

    menuTrigger.setAttribute(
        "aria-label",
        `Options for ${title}`
    );

    menuTrigger.setAttribute("aria-haspopup", "true");
    menuTrigger.setAttribute("aria-expanded", "false");


    const menu = document.createElement("div");

    menu.className = "session-actions-menu";


    // Rename

    const renameItem = createSessionMenuItem(
        "Rename",
        () => renameSession(session.id)
    );


    // Pin / Unpin

    const pinItem = createSessionMenuItem(
        session.pinned
            ? "Unpin conversation"
            : "Pin conversation",
        () => toggleSessionPin(session.id, !session.pinned)
    );


    // Archive / Unarchive

    const archiveItem = createSessionMenuItem(
        isArchived
            ? "Restore conversation"
            : "Archive conversation",
        () => {

            if (isArchived) {

                unarchiveSession(session.id);

            } else {

                archiveSession(session.id);

            }

        }
    );


    // Export

    const exportItem = createSessionMenuItem(
        "Export as .txt",
        () => exportConversation(session.id)
    );


    // Separator

    const separator = document.createElement("div");

    separator.className = "session-menu-separator";


    // Delete

    const deleteItem = createSessionMenuItem(
        "Delete conversation",
        () => deleteSession(session.id, isArchived),
        { danger: true }
    );


    // Menu order

    menu.appendChild(renameItem);
    menu.appendChild(pinItem);
    menu.appendChild(archiveItem);
    menu.appendChild(exportItem);
    menu.appendChild(separator);
    menu.appendChild(deleteItem);


    // Toggle menu

    menuTrigger.addEventListener("click", event => {

        event.stopPropagation();

        const shouldOpen = !menu.classList.contains("open");

        closeSessionMenus();

        if (shouldOpen) {

            menu.classList.add("open");

            menuTrigger.setAttribute("aria-expanded", "true");

        } else {

            menuTrigger.setAttribute("aria-expanded", "false");

        }

    });

    menu.addEventListener("click", event => {
        event.stopPropagation();
    });


    menuWrapper.appendChild(menuTrigger);
    menuWrapper.appendChild(menu);

    sessionRow.appendChild(sessionElement);
    sessionRow.appendChild(menuWrapper);

    return sessionRow;

}


// ======================================
// DISPLAY ACTIVE SESSION LIST
// ======================================

function renderSessionList() {

    sessionList.innerHTML = "";

    const searchTerm = sessionSearchInput.value
        .trim()
        .toLocaleLowerCase();

    const filteredSessions = sessions.filter(session =>

        (session.title || "New Conversation")
            .toLocaleLowerCase()
            .includes(searchTerm)

    );


    if (filteredSessions.length === 0) {

        const emptyMessage = document.createElement("p");

        emptyMessage.className = "session-search-empty";

        emptyMessage.textContent = searchTerm
            ? "No active conversations found."
            : "No conversations yet.";

        sessionList.appendChild(emptyMessage);

    } else {

        filteredSessions.forEach(session => {

            sessionList.appendChild(
                createSessionRow(session, false)
            );

        });

    }

    renderArchivedSessionList();

}


// ======================================
// DISPLAY ARCHIVED SESSION LIST
// ======================================

function renderArchivedSessionList() {

    archivedSessionList.innerHTML = "";

    const searchTerm = sessionSearchInput.value
        .trim()
        .toLocaleLowerCase();

    const filteredArchivedSessions = archivedSessions.filter(session =>

        (session.title || "New Conversation")
            .toLocaleLowerCase()
            .includes(searchTerm)

    );


    // Update archived count

    archivedCount.textContent = archivedSessions.length;


    if (filteredArchivedSessions.length === 0) {

        const emptyMessage = document.createElement("p");

        emptyMessage.className = "archived-empty-message";

        emptyMessage.textContent = searchTerm
            ? "No matching archived conversations."
            : "No archived conversations.";

        archivedSessionList.appendChild(emptyMessage);

    } else {

        filteredArchivedSessions.forEach(session => {

            archivedSessionList.appendChild(
                createSessionRow(session, true)
            );

        });

    }

}


// ======================================
// GLOBAL MENU EVENTS
// ======================================

document.addEventListener("click", () => {

    closeSessionMenus();

});

document.addEventListener("keydown", event => {

    if (event.key === "Escape") {
        closeSessionMenus();
    }

});


// ======================================
// RENAME CONVERSATION
// ======================================

async function renameSession(sessionId) {

    const session = findSession(sessionId);

    if (!session) {

        showError("Conversation not found.");

        return;

    }

    const currentTitle = session.title || "New Conversation";

    const enteredTitle = window.prompt(
        "Enter a new conversation title:",
        currentTitle
    );

    if (enteredTitle === null) {
        return;
    }

    const newTitle = enteredTitle.trim();

    if (!newTitle) {

        window.alert("Conversation title cannot be empty.");

        return;

    }

    if (newTitle.length > 80) {

        window.alert(
            "Please keep the title within 80 characters."
        );

        return;

    }

    if (newTitle === currentTitle) {
        return;
    }

    try {

        await apiRequest(
            `/sessions/${sessionId}/rename`,
            {
                method: "PATCH",
                body: JSON.stringify({
                    title: newTitle
                })
            }
        );

        await refreshSessionsFromAPI();

    } catch (error) {

        console.error(
            "Failed to rename conversation:",
            error
        );

        showError(
            `Unable to rename conversation: ${error.message}`
        );

    }

}


// ======================================
// SWITCH SESSION
// ======================================

async function switchSession(sessionId) {

    if (sessionId === currentSessionId) {
        return;
    }

    const sessionExists = sessions.some(
        session => session.id === sessionId
    );

    if (!sessionExists) {
        showError("This conversation is not available.");
        return;
    }

    currentSessionId = sessionId;

    saveSessions();

    renderSessionList();

    await loadConversationHistory(sessionId);

}


// ======================================
// ARCHIVE CONVERSATION
// ======================================

async function archiveSession(sessionId) {

    const session = sessions.find(
        item => item.id === sessionId
    );

    if (!session) {
        showError("Active conversation not found.");
        return;
    }

    try {

        await apiRequest(
            `/sessions/${sessionId}/archive`,
            {
                method: "PATCH",
                body: JSON.stringify({
                    archived: true
                })
            }
        );

        const wasCurrentSession = currentSessionId === sessionId;

        await refreshSessionsFromAPI();

        if (wasCurrentSession) {

            if (sessions.length > 0) {

                currentSessionId = sessions[0].id;

                saveSessions();

                renderSessionList();

                await loadConversationHistory(currentSessionId);

            } else {

                currentSessionId = null;

                saveSessions();

                clearChat();

                await createNewSession();

            }

        }

        console.log("Conversation archived:", sessionId);

    } catch (error) {

        console.error(
            "Failed to archive conversation:",
            error
        );

        showError(
            `Unable to archive conversation: ${error.message}`
        );

    }

}


// ======================================
// UNARCHIVE / RESTORE CONVERSATION
// ======================================

async function unarchiveSession(sessionId) {

    const session = archivedSessions.find(
        item => item.id === sessionId
    );

    if (!session) {
        showError("Archived conversation not found.");
        return;
    }

    try {

        await apiRequest(
            `/sessions/${sessionId}/archive`,
            {
                method: "PATCH",
                body: JSON.stringify({
                    archived: false
                })
            }
        );

        await refreshSessionsFromAPI();

        console.log("Conversation restored:", sessionId);

    } catch (error) {

        console.error(
            "Failed to restore conversation:",
            error
        );

        showError(
            `Unable to restore conversation: ${error.message}`
        );

    }

}


// ======================================
// EXPORT / DOWNLOAD CONVERSATION
// ======================================

async function exportConversation(sessionId) {

    const session = findSession(sessionId);

    if (!session) {

        showError("Conversation not found.");

        return;

    }

    try {

        const data = await apiRequest(
            `/sessions/${sessionId}/history`
        );

        const messages = Array.isArray(data.history)
            ? data.history
            : [];

        const title = session.title || "New Conversation";

        const exportLines = [

            "GEMINI AI CHATBOT - CONVERSATION EXPORT",
            "========================================",
            "",
            `Title: ${title}`,
            `Created: ${formatSessionTimestamp(session.created_at)}`,
            `Last updated: ${formatSessionTimestamp(session.updated_at)}`,
            `Exported: ${new Date().toLocaleString()}`,
            "",
            "CONVERSATION",
            "============",
            ""

        ];

        if (messages.length === 0) {

            exportLines.push(
                "No messages in this conversation."
            );

        } else {

            messages.forEach(message => {

                const role = message.role === "user"
                    ? "YOU"
                    : "GEMINI";

                exportLines.push(`${role}:`);
                exportLines.push(message.content || "");
                exportLines.push("");

            });

        }

        exportLines.push("");
        exportLines.push("========================================");
        exportLines.push("Exported from Gemini AI Chatbot");

        const fileContent = exportLines.join("\n");

        const blob = new Blob(
            [fileContent],
            {
                type: "text/plain;charset=utf-8"
            }
        );

        const downloadUrl = URL.createObjectURL(blob);

        const downloadLink = document.createElement("a");

        const safeFileName = title
            .replace(/[\\/:*?"<>|]/g, "")
            .replace(/\s+/g, "_")
            .slice(0, 80) || "conversation";

        downloadLink.href = downloadUrl;
        downloadLink.download = `${safeFileName}.txt`;

        document.body.appendChild(downloadLink);

        downloadLink.click();

        downloadLink.remove();

        URL.revokeObjectURL(downloadUrl);

    } catch (error) {

        console.error(
            "Failed to export conversation:",
            error
        );

        showError(
            `Unable to export conversation: ${error.message}`
        );

    }

}


// ======================================
// DELETE SAVED SESSION
// ======================================

async function deleteSession(sessionId, isArchived = false) {

    const session = findSession(sessionId);

    if (!session) {
        return;
    }

    const confirmed = window.confirm(

        `Are you sure you want to delete "${session.title}"?\n\nThis will permanently delete the conversation.`

    );

    if (!confirmed) {
        return;
    }

    try {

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


        // Remove from the correct frontend list

        sessions = sessions.filter(
            item => item.id !== sessionId
        );

        archivedSessions = archivedSessions.filter(
            item => item.id !== sessionId
        );


        // If the deleted session was currently open

        if (!isArchived && currentSessionId === sessionId) {

            if (sessions.length > 0) {

                currentSessionId = sessions[0].id;

                saveSessions();

                renderSessionList();

                await loadConversationHistory(
                    currentSessionId
                );

            } else {

                currentSessionId = null;

                saveSessions();

                renderSessionList();

                clearChat();

                await createNewSession();

            }

        } else {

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
// PIN / UNPIN SAVED SESSION
// ======================================

async function toggleSessionPin(sessionId, pinned) {

    try {

        await apiRequest(
            `/sessions/${sessionId}/pin`,
            {
                method: "PATCH",
                body: JSON.stringify({
                    pinned: pinned
                })
            }
        );

        // Reload both lists to apply the backend ordering.

        await refreshSessionsFromAPI();

    } catch (error) {

        console.error(
            "Failed to update conversation pin:",
            error
        );

        showError(
            `Unable to ${pinned ? "pin" : "unpin"} conversation: ${error.message}`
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

            const type = message.role === "user"
                ? "user"
                : "bot";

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

        // Refresh active and archived lists from SQLite.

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

chatForm.addEventListener("submit", async event => {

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

messageInput.addEventListener("keydown", event => {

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
// SEARCH ACTIVE AND ARCHIVED CONVERSATIONS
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
